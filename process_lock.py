"""Exclusive advisory lock in an owner-controlled directory, released by the OS.
Never unlink the lock file: competing processes must lock the same inode.
"""
import os
import stat
from contextlib import contextmanager

@contextmanager
def exclusive_lock(path):
    flags = os.O_CREAT | os.O_RDWR | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NONBLOCK", 0)
    try:
        existing = os.lstat(path)
    except FileNotFoundError:
        existing = None
    if existing is not None and not stat.S_ISREG(existing.st_mode):
        raise ValueError("invalid lock path")
    fd = os.open(path, flags, 0o600)
    try:
        st = os.fstat(fd)
        if (not stat.S_ISREG(st.st_mode) or st.st_nlink != 1
                or (existing is not None and (st.st_dev, st.st_ino) != (existing.st_dev, existing.st_ino))):
            raise ValueError("invalid lock file")
        if os.name == "posix":
            import fcntl
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        elif os.name == "nt":
            import msvcrt
            # Windows byte-range locks may cover a byte beyond end of file.
            os.lseek(fd, 0, os.SEEK_SET)
            msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
        else:
            raise RuntimeError("unsupported lock platform")
        yield
    finally:
        os.close(fd)
