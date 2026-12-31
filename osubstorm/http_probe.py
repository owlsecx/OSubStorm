from typing import TYPE_CHECKING as _TYPE_CHECKING

from .deps import Dict, List, Optional, Tuple, requests
from .dns import _batch


if _TYPE_CHECKING:
    import requests

# ══════════════════════════════════════════════════════════════════════════════
#   HTTP PROBER
# ══════════════════════════════════════════════════════════════════════════════


def http_probe(sub: str,
               session: "requests.Session",
               timeout: float = 5.0) -> Optional[Tuple[int, str]]:
    """(status, final address). The certificate is not checked here: a host
    with a bad one is found all the same."""
    for scheme in ("https", "http"):
        try:
            with session.get(f"{scheme}://{sub}", timeout=timeout, allow_redirects=True,
                             verify=False, stream=True) as r:
                return r.status_code, r.url
        except (requests.RequestException, UnicodeError, ValueError):
            pass
    return None


def probe_batch(subs: List[str], session: "requests.Session", threads: int = 25,
                progress_cb=None) -> Dict[str, Optional[Tuple[int, str]]]:
    return _batch(lambda s: http_probe(s, session), subs, threads, progress_cb)
