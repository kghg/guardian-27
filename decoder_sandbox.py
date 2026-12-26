"""Opt-in Linux read-only FFmpeg/ffprobe subprocess sandbox candidate.

No fallback when GUARDIAN_DECODER_SANDBOX=required. This covers read/probe and canonical output encoders, not in-process Pillow/OpenCV/ONNX.
It requires an independently validated bubblewrap and Linux user namespaces.
"""
from pathlib import Path
import os
import stat
import sys

BWRAP = Path('/usr/bin/bwrap')
BINARIES = {'ffmpeg': Path('/usr/bin/ffmpeg'), 'ffprobe': Path('/usr/bin/ffprobe')}


def _base(args):
    if sys.platform != 'linux' or not BWRAP.is_file():
        raise RuntimeError('required decoder sandbox unavailable')
    program = BINARIES.get(args[0])
    if program is None or not program.is_file():
        raise ValueError('unapproved decoder')
    command = [str(BWRAP), '--die-with-parent', '--unshare-all', '--new-session',
               '--clearenv', '--setenv', 'PATH', '/usr/bin', '--setenv', 'LANG', 'C',
               '--setenv', 'ORT_DISABLE_TELEMETRY', '1',
               '--dir', '/usr', '--dir', '/usr/bin', '--dir', '/etc', '--dir', '/media',
               '--dev', '/dev', '--proc', '/proc', '--tmpfs', '/tmp', '--chdir', '/tmp']
    for name in ('/usr/lib', '/usr/lib64', '/lib', '/lib64', '/etc/ld.so.cache', '/usr/share/ffmpeg'):
        p = Path(name)
        if p.is_symlink():
            command += ['--symlink', os.readlink(p), name]
        elif p.exists():
            command += ['--ro-bind', name, name]
    command += ['--ro-bind', str(program), str(program)]
    return command, program


def sandbox_command(args, source):
    command, program = _base(args)
    original = Path(source)
    if original.is_symlink():
        raise ValueError('decoder source symlink')
    path = original.resolve(strict=True)
    if not stat.S_ISREG(path.stat().st_mode):
        raise ValueError('decoder source must be regular')
    if sum(str(x) == str(source) for x in args[1:]) != 1:
        raise ValueError('ambiguous decoder source')
    command += ['--ro-bind', str(path), '/media/source', '--']
    return command + [str(program), *('/media/source' if str(x) == str(source) else str(x) for x in args[1:])]


def _outer_required():
    # The outer read-only namespace covers decoder/encoder subprocesses as well.
    # Do not trust the environment flag alone or silently run without isolation.
    from filesystem_sandbox import assert_inner
    from native_egress import _installed
    if not _installed:
        raise RuntimeError("required outer egress isolation unavailable")
    assert_inner()


def encoder_command(args, target, audio_source=None):
    """Bind only the newly-created output and optional PCM file, never the parent directory."""
    mode = os.environ.get('GUARDIAN_DECODER_SANDBOX', 'baseline')
    if mode == 'baseline':
        return list(args)
    if mode == 'outer-required':
        _outer_required()
        return list(args)
    if mode != 'required':
        raise ValueError('invalid decoder sandbox mode')
    command, program = _base(args)
    if args[0] != 'ffmpeg' or str(args[-1]) != str(target):
        raise ValueError('unexpected encoder target')
    target = Path(target)
    parent = target.parent
    if parent.is_symlink() or not parent.is_dir() or parent.stat().st_uid != os.getuid() or parent.stat().st_mode & 0o077:
        raise ValueError('encoder output must be in a private directory')
    if target.exists() or target.is_symlink():
        raise ValueError('encoder output must be new')
    mapped = list(args[1:-1])
    if audio_source is not None:
        audio = Path(audio_source)
        if audio.is_symlink() or audio.parent != parent or not audio.is_file() or mapped.count(str(audio)) != 1:
            raise ValueError('invalid PCM input')
        command += ['--ro-bind', str(audio.resolve(strict=True)), '/media/audio.pcm']
        mapped = ['/media/audio.pcm' if x == str(audio) else x for x in mapped]
    fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    os.close(fd)
    command += ['--bind', str(target.resolve(strict=True)), '/media/output.webm', '--']
    return command + [str(program), '-y', *mapped, '/media/output.webm']


def decoder_command(args, source):
    mode = os.environ.get('GUARDIAN_DECODER_SANDBOX', 'baseline')
    if mode == 'baseline':
        return list(args)
    if mode == 'outer-required':
        _outer_required()
        return list(args)
    if mode != 'required':
        raise ValueError('invalid decoder sandbox mode')
    return sandbox_command(args, source)
