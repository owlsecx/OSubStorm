from .deps import Dict, List, Optional, Tuple, concurrent, secrets, socket, struct
from .session import _takeover_hint


# ══════════════════════════════════════════════════════════════════════════════
#   DNS RESOLVER
# ══════════════════════════════════════════════════════════════════════════════


def resolve_subdomain(sub: str) -> Optional[str]:
    """First address of a name, IPv4 before IPv6; None when it has none."""
    try:
        found = socket.getaddrinfo(sub, None, type=socket.SOCK_STREAM)
    except (OSError, UnicodeError):
        return None
    return sorted(found, key=lambda x: x[0] != socket.AF_INET)[0][4][0]


def _batch(work, items: List[str], threads: int, progress_cb=None) -> Dict:
    results: Dict = {}
    ex = concurrent.futures.ThreadPoolExecutor(max_workers=threads)
    try:
        jobs = {ex.submit(work, item): item for item in items}
        for fut in concurrent.futures.as_completed(jobs):
            results[jobs[fut]] = fut.result()
            if progress_cb:
                progress_cb(len(results), len(items))
    finally:
        ex.shutdown(wait=False, cancel_futures=True)
    return results


def resolve_batch(subs: List[str], threads: int = 50, progress_cb=None) -> Dict[str, Optional[str]]:
    return _batch(resolve_subdomain, subs, threads, progress_cb)


# ── CNAME records that lead nowhere ───────────────────────────────────────────

def _name_server() -> str:
    try:
        with open("/etc/resolv.conf") as f:
            for line in f:
                part = line.split()
                if len(part) > 1 and part[0] == "nameserver":
                    return part[1].split("%")[0]
    except OSError:
        pass
    return "127.0.0.1"


def _read_name(packet: bytes, at: int) -> Tuple[str, int]:
    """(name, offset behind it); follows compression pointers."""
    labels, end = [], None
    for _ in range(128):
        size = packet[at]
        if size >= 0xC0:
            end = end or at + 2
            at = (size & 0x3F) << 8 | packet[at + 1]
        elif size:
            labels.append(packet[at + 1:at + 1 + size].decode("ascii", "replace"))
            at += 1 + size
        else:
            return ".".join(labels).lower(), end or at + 1
    raise ValueError("endless name")


def cname_of(sub: str, timeout: float = 3.0) -> str:
    """Target of the CNAME record of a name, "" when it has none."""
    server = _name_server()
    number = secrets.randbits(16)
    question = b"".join(bytes([len(x)]) + x.encode() for x in sub.split(".")) + b"\0" + struct.pack(">HH", 5, 1)
    try:
        with socket.socket(socket.AF_INET6 if ":" in server else socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.settimeout(timeout)
            s.connect((server, 53))
            s.send(struct.pack(">HHHHHH", number, 0x0100, 1, 0, 0, 0) + question)
            packet = s.recv(4096)
        if struct.unpack_from(">H", packet)[0] != number:
            return ""
        at = 12 + len(question)
        for _ in range(struct.unpack_from(">H", packet, 6)[0]):
            _, at = _read_name(packet, at)
            kind, _, _, size = struct.unpack_from(">HHIH", packet, at)
            at += 10
            if kind == 5:
                return _read_name(packet, at)[0]
            at += size
    except (OSError, ValueError, IndexError, struct.error):
        pass
    return ""


def dangling_cnames(dead: List[str], threads: int = 30) -> Dict[str, str]:
    """Names without an address whose CNAME points to a hosting service: the
    record should be removed before somebody else registers the target."""
    hints = {}
    for sub, target in _batch(cname_of, dead, threads).items():
        service = _takeover_hint(target)
        if service:
            hints[sub] = f"{target} ({service}) does not exist"
    return hints
