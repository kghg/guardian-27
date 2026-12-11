"""Linux kernel enforcement for the dedicated runtime process (not a full sandbox).
No outbound connect, addressed datagrams, ancillary descriptor transfers or io_uring.
Inherited accepted IPv4 loopback streams remain usable. Install before starting workers.
"""
import ctypes as C
import errno
import sys
import socket

_installed = False

def install():
    global _installed
    if _installed: return
    if sys.platform != 'linux':
        raise RuntimeError('native network isolation requires a verified platform implementation')
    lib = C.CDLL('libseccomp.so.2', use_errno=True)
    class Arg(C.Structure):
        _fields_ = [('arg', C.c_uint), ('op', C.c_int), ('a', C.c_uint64), ('b', C.c_uint64)]
    lib.seccomp_init.argtypes=[C.c_uint32]; lib.seccomp_init.restype=C.c_void_p
    lib.seccomp_release.argtypes=[C.c_void_p]
    lib.seccomp_syscall_resolve_name.argtypes=[C.c_char_p];lib.seccomp_syscall_resolve_name.restype=C.c_int
    lib.seccomp_rule_add_array.argtypes=[C.c_void_p,C.c_uint32,C.c_int,C.c_uint,C.POINTER(Arg)]
    lib.seccomp_attr_set.argtypes=[C.c_void_p,C.c_int,C.c_uint32]
    lib.seccomp_load.argtypes=[C.c_void_p]
    ctx=lib.seccomp_init(0x7fff0000) # ALLOW
    if not ctx: raise RuntimeError('seccomp initialization failed')
    deny=0x00050000 | errno.EPERM
    def rule(name, comparisons=()):
        nr=lib.seccomp_syscall_resolve_name(name.encode())
        if nr<0: raise RuntimeError('unresolved syscall: '+name)
        arr=(Arg*len(comparisons))(*comparisons)
        if lib.seccomp_rule_add_array(ctx,deny,nr,len(arr),arr)!=0:raise RuntimeError('seccomp rule failed: '+name)
    try:
        for name in ('bind','listen','connect','sendmsg','sendmmsg','socketpair','io_uring_setup','io_uring_enter','io_uring_register','ptrace','process_vm_readv','process_vm_writev','pidfd_getfd'):
            rule(name)
        rule('socket')  # the dedicated runtime has already bound its only listener
        rule('sendto',[Arg(4,1,0,0)]) # connected send() uses NULL destination
        if lib.seccomp_attr_set(ctx,4,1)!=0:raise RuntimeError('seccomp TSYNC failed')
        if lib.seccomp_load(ctx)!=0:raise RuntimeError('seccomp load failed')
        _installed=True
    finally:lib.seccomp_release(ctx)
