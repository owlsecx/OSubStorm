from .deps import Optional, secrets
from .dns import resolve_subdomain


# ══════════════════════════════════════════════════════════════════════════════
#   WILDCARD DETECTION
# ══════════════════════════════════════════════════════════════════════════════


def detect_wildcard(domain: str) -> Optional[str]:
    """Address that a name nobody has created gets, None if there is none."""
    return resolve_subdomain(f"osubstorm-{secrets.token_hex(8)}.{domain}")
