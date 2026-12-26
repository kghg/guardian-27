"""Filter known historical Linux log fields on stdin. Review before sharing."""
import re
import sys


def redact(text):
    """Preserve JSON escaping, whitespace, line numbers and runner results."""
    for pattern, placeholder in (
        (r"/(?:home|Users)/[^/\s'\"\\]+", "<USER_HOME>"),
        (r"/mnt/data/[^/\s'\"\\]+", "<WORKSPACE>"),
        (r"/(?:opt|usr)/(?:[\w.-]+/)*bin/python[\d.]*\b", "<PYTHON_EXECUTABLE>"),
        (r"/tmp/[^/\s'\"\\]+(?=/[^\s'\"]*(?:artifact_tool|spreadsheet))", "<EXTERNAL_TOOL_PATH>"),
        (r"/tmp/[^/\s'\"\\]+", "<TEST_TMP>"),
        (r"(?<=subprocess )\d+(?= is still running)", "<PID>"),
        (r"(?<=FileIO name=)\d+", "<FD>"),
    ):
        text = re.sub(pattern, placeholder, text)
    return text


def main():
    try:
        source = sys.stdin.buffer.read().decode("utf-8")
        sys.stdout.buffer.write(redact(source).encode("utf-8"))
    except (OSError, UnicodeError):
        print("Cannot process UTF-8 evidence", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
