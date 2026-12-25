"""Defense in depth for Python runtime, not a native-code OS sandbox."""
import ipaddress
import os
import sys
import socket

_installed = False

def loopback(host):
    if isinstance(host, bytes):
        try: host = host.decode('ascii')
        except UnicodeError: return False
    try: return ipaddress.ip_address(host).is_loopback
    except (ValueError, TypeError): return False

def _audit(event, args):
    if event in ('socket.connect', 'socket.bind', 'socket.sendto'):
        sock, address = args[:2]
        if sock.family in (socket.AF_INET, socket.AF_INET6):
            if not isinstance(address, tuple) or not loopback(address[0]):
                raise PermissionError('Guardian runtime: non-loopback network denied')
        elif sock.family != getattr(socket, 'AF_UNIX', -1):
            raise PermissionError('Guardian runtime: unsupported socket family')
    elif event in ('socket.getaddrinfo','socket.gethostbyname','socket.gethostbyname_ex','socket.gethostbyaddr'):
        if not loopback(args[0]):
            raise PermissionError('Guardian runtime: external name resolution denied')

def disable_ort_telemetry():
    # ORT 1DS checks this during native initialization, including via NudeNet.
    # Override inherited values. The Python API alone can be too late.
    if os.environ.get("ORT_DISABLE_TELEMETRY") != "1":
        os.environ["ORT_DISABLE_TELEMETRY"] = "1"


def private_ort():
    disable_ort_telemetry()
    import onnxruntime as ort
    ort.disable_telemetry_events()
    return ort


def install():
    global _installed
    disable_ort_telemetry()
    if _installed: return
    os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', HF_DATASETS_OFFLINE='1', HF_HUB_DISABLE_TELEMETRY='1', DO_NOT_TRACK='1')
    sys.addaudithook(_audit)
    _installed = True
