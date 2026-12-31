from .deps import Dict, requests
from .session import make_session


# ══════════════════════════════════════════════════════════════════════════════
#   WHOIS LOOKUP
# ══════════════════════════════════════════════════════════════════════════════


def whois_lookup(domain: str) -> Dict[str, str]:
    """Registration data by RDAP; for a subdomain that of its domain."""
    labels = domain.split(".")
    session = make_session()
    status = 0
    try:
        for i in range(len(labels) - 1):
            name = ".".join(labels[i:])
            r = session.get(f"https://rdap.org/domain/{name}", timeout=15)
            status = r.status_code
            if status == 200:
                return _rdap_fields(name, r.json())
    except requests.RequestException as e:
        return {"error": f"no answer ({type(e).__name__})"}
    except (ValueError, TypeError, AttributeError):
        return {"error": "unexpected answer"}
    if status == 404:
        return {"error": "not registered, or its registry offers no RDAP"}
    return {"error": f"HTTP {status}"}


def _rdap_fields(name: str, data: Dict) -> Dict[str, str]:
    dates = {e.get("eventAction"): e.get("eventDate") for e in data.get("events") or []}
    result = {
        "domain":      name,
        "handle":      data.get("handle"),
        "status":      ", ".join(data.get("status") or []),
        "registered":  dates.get("registration"),
        "expires":     dates.get("expiration"),
        "updated":     dates.get("last changed"),
        "nameservers": ", ".join(n["ldhName"].lower() for n in data.get("nameservers") or [] if n.get("ldhName")),
    }
    for entity in data.get("entities") or []:
        if "registrar" in (entity.get("roles") or []):
            for field in (entity.get("vcardArray") or ["", []])[1]:
                if field[0] == "fn":
                    result["registrar"] = str(field[3])
    return {k: v or "N/A" for k, v in result.items()}
