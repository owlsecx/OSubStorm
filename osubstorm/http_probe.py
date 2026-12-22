from typing import TYPE_CHECKING as _TYPE_CHECKING


from .deps import Dict, List, Optional, Tuple, concurrent, threading

if _TYPE_CHECKING:
    import requests

# ══════════════════════════════════════════════════════════════════════════════
#   HTTP PROBER
# ══════════════════════════════════════════════════════════════════════════════

def http_probe(sub: str,
               session: "requests.Session",
               timeout: float = 5.0) -> Optional[Tuple[int, str]]:
    for scheme in ("https", "http"):
        try:
            r = session.get(f"{scheme}://{sub}", timeout=timeout,
                            allow_redirects=True, verify=False)
            return r.status_code, r.url
        except Exception:
            pass
    return None

def probe_batch(subs: List[str],
                session: "requests.Session",
                threads: int = 25,
                progress_cb=None) -> Dict[str, Optional[Tuple[int, str]]]:
    results: Dict[str, Optional[Tuple[int, str]]] = {}
    done_count = [0]
    lock = threading.Lock()

    with concurrent.futures.ThreadPoolExecutor(max_workers=threads) as ex:
        future_map = {ex.submit(http_probe, s, session): s for s in subs}
        for fut in concurrent.futures.as_completed(future_map):
            sub = future_map[fut]
            results[sub] = fut.result()
            with lock:
                done_count[0] += 1
                if progress_cb:
                    progress_cb(done_count[0], len(subs))
    return results
