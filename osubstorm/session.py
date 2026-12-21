

from .deps import re, requests
from .ui import C, color

# ══════════════════════════════════════════════════════════════════════════════
#   HTTP SESSION
# ══════════════════════════════════════════════════════════════════════════════

def make_session() -> "requests.Session":
    s = requests.Session()
    s.headers.update({
        "User-Agent": "OSubStorm/1.0 (owlsec.org; passive recon)",
        "Accept":     "application/json, text/plain, */*",
        "Accept-Language": "en-US,en;q=0.9",
    })
    s.verify = False
    return s


# ══════════════════════════════════════════════════════════════════════════════

# ── Offline-safe parsers (used by --self-test; no network) ───────────────────
_DOMAIN_RE = re.compile(
    r"^(?=.{1,253}$)(?!-)[A-Za-z0-9-]{1,63}(?<!-)(\.(?!-)[A-Za-z0-9-]{1,63}(?<!-))+$"
)

def _normalize_sub(raw: str, domain: str) -> str:
    s = (raw or "").strip().lower().lstrip("*.")
    if s.endswith("." + domain) or s == domain:
        return s
    return ""

def _parse_crtsh_json(payload, domain: str) -> set:
    out = set()
    try:
        for e in payload:
            for part in str(e.get("name_value", "")).split("\n"):
                n = _normalize_sub(part, domain)
                if n:
                    out.add(n)
    except Exception:
        pass
    return out

def _parse_hackertarget_text(text: str, domain: str) -> set:
    out = set()
    if "error" in (text or "").lower():
        return out
    for line in (text or "").splitlines():
        if "," in line:
            n = _normalize_sub(line.split(",")[0], domain)
            if n:
                out.add(n)
    return out

def _takeover_hint(cname: str) -> str:
    """Return a passive takeover hint label for known dangling CNAME targets."""
    c = (cname or "").lower()
    needles = {
        "github.io": "GitHub Pages",
        "herokuapp.com": "Heroku",
        "cloudfront.net": "CloudFront",
        "s3.amazonaws.com": "AWS S3",
        "azurewebsites.net": "Azure",
        "ghost.io": "Ghost",
        "shopify.com": "Shopify",
        "surge.sh": "Surge",
    }
    for k, v in needles.items():
        if k in c:
            return v
    return ""

def action_self_test() -> int:
    print(color("  ┌─ OFFLINE SANDBOX SELF-TEST", C.YELLOW if hasattr(C,"YELLOW") else ""))
    n = 0
    try:
        domain = "example.com"
        assert _normalize_sub("*.API.Example.COM", domain) == "api.example.com"
        assert _normalize_sub("evil.com", domain) == ""
        print(color("  [✔] normalize OK", getattr(C, "GREEN", ""))); n += 1
        crt = _parse_crtsh_json([
            {"name_value": "a.example.com\nb.example.com"},
            {"name_value": "*.c.example.com"},
            {"name_value": "other.net"},
        ], domain)
        assert crt == {"a.example.com", "b.example.com", "c.example.com"}
        print(color("  [✔] crt.sh JSON parser OK", getattr(C, "GREEN", ""))); n += 1
        ht = _parse_hackertarget_text(
            "www.example.com,1.2.3.4\nmail.example.com,1.2.3.5\nerror elsewhere",
            domain,
        )
        # 'error' in text triggers empty — use clean text
        ht = _parse_hackertarget_text(
            "www.example.com,1.2.3.4\nmail.example.com,1.2.3.5\n",
            domain,
        )
        assert "www.example.com" in ht and "mail.example.com" in ht
        print(color("  [✔] HackerTarget parser OK", getattr(C, "GREEN", ""))); n += 1
        assert _takeover_hint("shop.example.github.io") == "GitHub Pages"
        assert _takeover_hint("cdn.cloudfront.net") == "CloudFront"
        assert _takeover_hint("ok.example.com") == ""
        print(color("  [✔] takeover hint map OK", getattr(C, "GREEN", ""))); n += 1
        assert _DOMAIN_RE.match("sub.example.com")
        assert not _DOMAIN_RE.match("-bad..com")
        print(color("  [✔] domain regex OK", getattr(C, "GREEN", ""))); n += 1
        print(color(f"  [✔] Sandbox passed ({n}/5). No network used.", getattr(C, "GREEN", "")))
        return 0
    except Exception as exc:
        print(color(f"  [✘] Self-test failed: {exc}", getattr(C, "RED", "")))
        return 1
