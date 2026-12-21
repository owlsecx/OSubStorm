

from .deps import Dict, List, Optional, concurrent, socket, threading

# ══════════════════════════════════════════════════════════════════════════════
#   DNS RESOLVER
# ══════════════════════════════════════════════════════════════════════════════

def resolve_subdomain(sub: str) -> Optional[str]:
    try:
        return socket.gethostbyname(sub)
    except Exception:
        return None

def resolve_batch(subs: List[str],
                  threads: int = 50,
                  progress_cb=None) -> Dict[str, Optional[str]]:
    results: Dict[str, Optional[str]] = {}
    done_count = [0]
    lock = threading.Lock()

    with concurrent.futures.ThreadPoolExecutor(max_workers=threads) as ex:
        future_map = {ex.submit(resolve_subdomain, s): s for s in subs}
        for fut in concurrent.futures.as_completed(future_map):
            sub = future_map[fut]
            results[sub] = fut.result()
            with lock:
                done_count[0] += 1
                if progress_cb:
                    progress_cb(done_count[0], len(subs))
    return results
