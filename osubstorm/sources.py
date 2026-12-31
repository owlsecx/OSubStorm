from typing import TYPE_CHECKING as _TYPE_CHECKING

from .deps import Any, Dict, List, Optional, Set, os, re, requests, time
from .session import _hosts_of_urls, _normalize_sub, _parse_crtsh_json, _parse_hackertarget_text


if _TYPE_CHECKING:
    import requests

# ══════════════════════════════════════════════════════════════════════════════
#   DATA SOURCES
# ══════════════════════════════════════════════════════════════════════════════


class SourceError(Exception):
    """A source gave no usable answer; the text says why."""


# Sources that answer only with a key of the user (all have free accounts)
KEYS = {
    "AlienVault":     "OTX_API_KEY",
    "Shodan":         "SHODAN_API_KEY",
    "VirusTotal":     "VT_API_KEY",
    "SecurityTrails": "SECURITYTRAILS_API_KEY",
}


class Sources:
    def __init__(self, session: "requests.Session"):
        self.sess = session

    def _get(self, url: str, timeout: int = 20, params=None,
             headers: Optional[Dict] = None) -> "requests.Response":
        try:
            r = self.sess.get(url, timeout=timeout, params=params, headers=headers)
            if r.status_code in (502, 503, 504):        # overloaded: once more
                time.sleep(3)
                r = self.sess.get(url, timeout=timeout, params=params, headers=headers)
        except requests.Timeout:
            raise SourceError("no answer in time") from None
        except requests.RequestException as e:
            raise SourceError(f"no connection ({type(e).__name__})") from None
        if r.status_code != 200:
            reason = {401: "key refused", 403: "access refused", 429: "too many requests, try later"}
            raise SourceError(f"HTTP {r.status_code} {reason.get(r.status_code, r.reason or '')}".strip())
        return r

    def _json(self, *args, **kw) -> Any:
        try:
            return self._get(*args, **kw).json()
        except ValueError:
            raise SourceError("the answer is not JSON") from None

    @staticmethod
    def _names(names, domain: str) -> Set[str]:
        return {_normalize_sub(str(n), domain) for n in names} - {""}

    # ── Without a key ─────────────────────────────────────────────────────────

    def crtsh(self, domain: str) -> Set[str]:
        return _parse_crtsh_json(self._json("https://crt.sh/", 60, {"q": f"%.{domain}", "output": "json"}), domain)

    def certspotter(self, domain: str) -> Set[str]:
        """Certificate Transparency, too: useful while crt.sh is overloaded."""
        found: Set[str] = set()
        params = {"domain": domain, "include_subdomains": "true", "expand": "dns_names"}
        for _ in range(5):
            try:
                page = self._json("https://api.certspotter.com/v1/issuances", params=params)
            except SourceError:
                if found:           # the free quota ended after some pages
                    break
                raise
            found |= self._names((n for c in page for n in c.get("dns_names") or []), domain)
            if len(page) < 100:
                break
            params["after"] = page[-1]["id"]
        return found

    def hackertarget(self, domain: str) -> Set[str]:
        text = self._get("https://api.hackertarget.com/hostsearch/", params={"q": domain}).text
        if "," not in text and re.search(r"error|exceeded", text, re.IGNORECASE):
            raise SourceError(text.strip()[:60])
        return _parse_hackertarget_text(text, domain)

    def rapiddns(self, domain: str) -> Set[str]:
        text = self._get(f"https://rapiddns.io/subdomain/{domain}", params={"full": "1", "down": "1"}).text
        # the names are cells of a table
        return self._names(re.findall(r">\s*([\w.-]+\." + re.escape(domain) + r")\.?\s*<", text), domain)

    def urlscan(self, domain: str) -> Set[str]:
        results = self._json("https://urlscan.io/api/v1/search/", params={"q": f"domain:{domain}", "size": 100})
        return self._names((part.get("domain", "") for res in results.get("results") or []
                            for part in (res.get("task") or {}, res.get("page") or {})), domain)

    def anubis(self, domain: str) -> Set[str]:
        return self._names(self._json(f"https://anubisdb.com/anubis/subdomains/{domain}"), domain)

    def wayback(self, domain: str) -> Set[str]:
        return _hosts_of_urls(self._get(
            "https://web.archive.org/cdx/search/cdx", 60,
            {"url": f"*.{domain}", "output": "text", "fl": "original", "collapse": "urlkey",
             "limit": "10000"}).text, domain)

    def commoncrawl(self, domain: str) -> Set[str]:
        """Pages of the newest crawl of the web."""
        crawls = self._json("https://index.commoncrawl.org/collinfo.json")
        r = self._get(crawls[0]["cdx-api"], 60, {"url": f"*.{domain}", "fl": "url", "limit": "10000"})
        return _hosts_of_urls(r.text, domain)

    # ── With a key ────────────────────────────────────────────────────────────

    def alienvault(self, domain: str) -> Set[str]:
        data = self._json(f"https://otx.alienvault.com/api/v1/indicators/domain/{domain}/passive_dns", 40,
                          headers={"X-OTX-API-KEY": os.environ[KEYS["AlienVault"]]})
        return self._names((rec.get("hostname", "") for rec in data.get("passive_dns") or []), domain)

    def shodan(self, domain: str) -> Set[str]:
        data = self._json(f"https://api.shodan.io/dns/domain/{domain}",
                          params={"key": os.environ[KEYS["Shodan"]]})
        return self._names((f"{sub}.{domain}" for sub in data.get("subdomains") or []), domain)

    def virustotal(self, domain: str) -> Set[str]:
        found: Set[str] = set()
        params = {"limit": "40"}
        for _ in range(10):
            try:
                data = self._json(f"https://www.virustotal.com/api/v3/domains/{domain}/subdomains", params=params,
                                  headers={"x-apikey": os.environ[KEYS["VirusTotal"]]})
            except SourceError:
                if found:
                    break
                raise
            found |= self._names((item.get("id", "") for item in data.get("data") or []), domain)
            params["cursor"] = (data.get("meta") or {}).get("cursor")
            if not params["cursor"]:
                break
        return found

    def securitytrails(self, domain: str) -> Set[str]:
        data = self._json(f"https://api.securitytrails.com/v1/domain/{domain}/subdomains",
                          headers={"APIKEY": os.environ[KEYS["SecurityTrails"]]})
        return self._names((f"{sub}.{domain}" for sub in data.get("subdomains") or []), domain)

    # ── Source registry ───────────────────────────────────────────────────────

    def all_sources(self) -> Dict[str, Any]:
        return {
            "crt.sh":          self.crtsh,
            "CertSpotter":     self.certspotter,
            "HackerTarget":    self.hackertarget,
            "RapidDNS":        self.rapiddns,
            "URLScan.io":      self.urlscan,
            "Anubis":          self.anubis,
            "Archive.org":     self.wayback,
            "CommonCrawl":     self.commoncrawl,
            "AlienVault":      self.alienvault,
            "Shodan":          self.shodan,
            "VirusTotal":      self.virustotal,
            "SecurityTrails":  self.securitytrails,
        }


def missing_key(name: str) -> str:
    """Name of the environment variable a source still needs, else ""."""
    variable = KEYS.get(name, "")
    return "" if os.environ.get(variable) else variable


def pick_sources(names: List[str], known) -> List[str]:
    """Source names as somebody writes them → their real names; raises ValueError."""
    plain = {re.sub(r"\W", "", k).lower(): k for k in known}
    picked = []
    for name in names:
        key = re.sub(r"\W", "", name).lower()
        match = plain.get(key) or next((v for k, v in plain.items() if key and k.startswith(key)), None)
        if not match:
            raise ValueError(f"unknown source: {name} (there are: {', '.join(known)})")
        picked.append(match)
    return picked
