"""Bounded regular-file snapshots, standard library only."""
import os, stat
from pathlib import Path

def read(p, limit=2 * 1024 * 1024):
    """Read one bounded regular-file snapshot, never follow a leaf symlink.

    Parent directories must still be controlled by the administrator.
    Nonblocking open prevents a swapped FIFO from hanging the reader on POSIX.
    """
    if type(limit) is not int or limit < 0:
        raise ValueError("invalid read limit")
    path = Path(p)
    before = path.lstat()
    if not stat.S_ISREG(before.st_mode) or before.st_size > limit:
        raise ValueError("file")
    flags = (os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
             | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_CLOEXEC", 0)
             | getattr(os, "O_BINARY", 0))
    fd = os.open(path, flags)
    with os.fdopen(fd, "rb") as stream:
        opened = os.fstat(stream.fileno())
        def identity(info):
            return (info.st_dev, info.st_ino, info.st_size,
                    info.st_mtime_ns, info.st_ctime_ns)
        if (not stat.S_ISREG(opened.st_mode) or opened.st_size > limit
                or identity(before) != identity(opened)):
            raise ValueError("file changed")
        data = stream.read(opened.st_size + 1)
        after = os.fstat(stream.fileno())
        if len(data) != opened.st_size or identity(opened) != identity(after):
            raise ValueError("file changed")
    return data

