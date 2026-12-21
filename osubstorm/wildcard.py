

from .deps import Optional
from .dns import resolve_subdomain

# ══════════════════════════════════════════════════════════════════════════════
#   WILDCARD DETECTION
# ══════════════════════════════════════════════════════════════════════════════

def detect_wildcard(domain: str) -> Optional[str]:
    test_sub = f"_osubstorm_wildcard_test_.{domain}"
    ip = resolve_subdomain(test_sub)
    return ip  # Returns IP if wildcard exists, None otherwise
