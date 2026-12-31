

from .deps import Dict, List

# ══════════════════════════════════════════════════════════════════════════════
#   SESSION & HISTORY
# ══════════════════════════════════════════════════════════════════════════════

_session: Dict = {
    "domain":      "",
    "subs":        set(),
    "dns_map":     None,
    "http_map":    None,
    "elapsed":     0.0,
    "wildcard_ip": None,
    "hints":       {},
    "sources":     {},
    "found_by":    {},
    "timestamp":   "",
}

_history: List[Dict] = []   # list of past session summaries

def _save_to_history():
    if _session["domain"]:
        _history.append({
            "domain":    _session["domain"],
            "total":     len(_session["subs"]),
            "elapsed":   _session["elapsed"],
            "timestamp": _session["timestamp"],
            "dns_alive": sum(1 for v in (_session["dns_map"] or {}).values() if v),
            "http_alive":sum(1 for v in (_session["http_map"] or {}).values() if v),
        })
