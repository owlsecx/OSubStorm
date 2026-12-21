

from .deps import Dict
from .session import make_session

# ══════════════════════════════════════════════════════════════════════════════
#   WHOIS LOOKUP
# ══════════════════════════════════════════════════════════════════════════════

def whois_lookup(domain: str) -> Dict[str, str]:
    result = {}
    try:
        r = make_session().get(
            f"https://rdap.org/domain/{domain}", timeout=15
        )
        if r.status_code == 200:
            data = r.json()
            result["handle"]  = data.get("handle", "N/A")
            result["status"]  = ", ".join(data.get("status", []))
            events = {e["eventAction"]: e["eventDate"]
                      for e in data.get("events", [])}
            result["registered"] = events.get("registration", "N/A")
            result["expires"]    = events.get("expiration", "N/A")
            result["updated"]    = events.get("last changed", "N/A")
            entities = data.get("entities", [])
            registrar = next(
                (e for e in entities
                 if "registrar" in e.get("roles", [])), None
            )
            if registrar:
                vcard = registrar.get("vcardArray", [[], []])[1]
                for field in vcard:
                    if field[0] == "fn":
                        result["registrar"] = field[3]
                        break
            ns_list = [n.get("ldhName", "")
                       for n in data.get("nameservers", [])]
            result["nameservers"] = ", ".join(ns_list) if ns_list else "N/A"
    except Exception as e:
        result["error"] = str(e)
    return result
