

from .deps import Optional, re, requests, urlsplit
from .constants import VERSION
from .ui import C, color

# ══════════════════════════════════════════════════════════════════════════════
#   HTTP SESSION
# ══════════════════════════════════════════════════════════════════════════════

def make_session() -> "requests.Session":
    s = requests.Session()
    s.headers.update({
        "User-Agent": f"OSubStorm/{VERSION} (owlsec.org; passive recon)",
        "Accept":     "application/json, text/plain, */*",
        "Accept-Language": "en-US,en;q=0.9",
    })
    return s


# ══════════════════════════════════════════════════════════════════════════════

# ── Offline-safe parsers (used by --self-test; no network) ───────────────────
_HOST_RE = re.compile(r"^(?=.{1,253}$)[a-z0-9_]([a-z0-9_-]{0,62})(\.[a-z0-9_][a-z0-9_-]{0,62})+$")
_DOMAIN_RE = re.compile(
    r"^(?=.{1,253}$)(?!-)[A-Za-z0-9-]{1,63}(?<!-)(\.(?!-)[A-Za-z0-9-]{1,63}(?<!-))+$"
)

_NSEC3_RE = re.compile(r"[0-9a-v]{32}\.")       # hashes of a signed zone, no host names


def clean_domain(text: str) -> Optional[str]:
    """Domain of what somebody typed or pasted (also a URL), None if it is none."""
    text = text.strip().strip("'\"").lower()
    try:
        host = urlsplit(text if "//" in text else "//" + text).hostname or ""
        host = host.rstrip(".").encode("idna").decode("ascii")
    except (UnicodeError, ValueError):
        return None
    if _DOMAIN_RE.match(host) and not host.replace(".", "").isdigit():
        return host
    return None


def _normalize_sub(raw: str, domain: str) -> str:
    s = (raw or "").strip().lower().lstrip("*.").rstrip(".")
    if (s == domain or s.endswith("." + domain)) and _HOST_RE.match(s) and not _NSEC3_RE.match(s):
        return s
    return ""


def _hosts_of_urls(text: str, domain: str) -> set:
    """Host names of a list of URLs; other names inside a URL do not count."""
    out = set()
    for line in (text or "").splitlines():
        try:
            out.add(_normalize_sub(urlsplit(line.strip()).hostname or "", domain))
        except ValueError:
            continue
    return out - {""}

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
        "herokudns.com": "Heroku",
        "cloudfront.net": "CloudFront",
        "amazonaws.com": "AWS",
        "azurewebsites.net": "Azure",
        "cloudapp.azure.com": "Azure",
        "trafficmanager.net": "Azure",
        "blob.core.windows.net": "Azure",
        "ghost.io": "Ghost",
        "myshopify.com": "Shopify",
        "surge.sh": "Surge",
    }
    for k, v in needles.items():
        if c == k or c.endswith("." + k):
            return v
    return ""

def action_self_test() -> int:
    print(color("  ┌─ OFFLINE SANDBOX SELF-TEST", C.YELLOW))
    n = 0
    try:
        domain = "example.com"
        assert _normalize_sub("*.API.Example.COM", domain) == "api.example.com"
        assert _normalize_sub("evil.com", domain) == ""
        print(color("  [✔] normalize OK", C.GREEN)); n += 1
        crt = _parse_crtsh_json([
            {"name_value": "a.example.com\nb.example.com"},
            {"name_value": "*.c.example.com"},
            {"name_value": "other.net"},
        ], domain)
        assert crt == {"a.example.com", "b.example.com", "c.example.com"}
        print(color("  [✔] crt.sh JSON parser OK", C.GREEN)); n += 1
        ht = _parse_hackertarget_text(
            "www.example.com,1.2.3.4\nmail.example.com,1.2.3.5\n",
            domain,
        )
        assert "www.example.com" in ht and "mail.example.com" in ht
        print(color("  [✔] HackerTarget parser OK", C.GREEN)); n += 1
        assert _takeover_hint("shop.example.github.io") == "GitHub Pages"
        assert _takeover_hint("cdn.cloudfront.net") == "CloudFront"
        assert _takeover_hint("github.io.example.com") == ""
        assert _takeover_hint("ok.example.com") == ""
        print(color("  [✔] takeover hint map OK", C.GREEN)); n += 1
        assert _DOMAIN_RE.match("sub.example.com")
        assert not _DOMAIN_RE.match("-bad..com")
        print(color("  [✔] domain regex OK", C.GREEN)); n += 1
        print(color(f"  [✔] Sandbox passed ({n}/5). No network used.", C.GREEN))
        return 0
    except Exception as exc:
        print(color(f"  [✘] Self-test failed: {exc}", C.RED))
        return 1
