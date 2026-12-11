"""Strict JSON at configuration and IPC trust boundaries."""
import json
import math
import re


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def _finite_float(value):
    parsed = float(value)
    if not math.isfinite(parsed):
        raise ValueError("non-finite JSON number")
    return parsed


def _reject_constant(_value):
    raise ValueError("invalid JSON constant")


_STRUCTURE = re.compile(r'["\\{}\[\]]')


def _check_depth(raw, limit=32):
    depth = 0
    quoted = False
    escaped_until = -1
    for match in _STRUCTURE.finditer(raw):
        char = match.group()
        if match.start() < escaped_until:
            continue
        if quoted:
            if char == '\\':
                escaped_until = match.start() + 2
            elif char == '"':
                quoted = False
        elif char == '"':
            quoted = True
        elif char in '{[':
            depth += 1
            if depth > limit:
                raise ValueError("JSON nesting limit")
        elif char in '}]':
            depth -= 1


def loads(raw):
    """Decode a bounded caller-supplied UTF-8 document or reject it."""
    if isinstance(raw, bytes):
        raw = raw.decode("utf-8", errors="strict")
    _check_depth(raw)
    try:
        return json.loads(raw, object_pairs_hook=_unique_object,
                          parse_float=_finite_float, parse_constant=_reject_constant)
    except RecursionError as exc:
        raise ValueError("JSON nesting limit") from exc
