from typing import TYPE_CHECKING as _TYPE_CHECKING


from .deps import Any, Dict, Optional, Set, re, time
from .session import _parse_crtsh_json, _parse_hackertarget_text

if _TYPE_CHECKING:
    import requests

#   DATA SOURCES
# ══════════════════════════════════════════════════════════════════════════════

class Sources:

    def __init__(self, session: "requests.Session"):
        self.sess = session

    def _get(self, url: str, timeout: int = 20,
             params=None, headers: Optional[Dict] = None) -> Optional["requests.Response"]:
        try:
            r = self.sess.get(url, timeout=timeout,
                              params=params, headers=headers)
            if r.status_code == 200:
                return r
        except Exception:
            pass
        return None

    # ── 1. crt.sh ────────────────────────────────────────────────────────────
    def crtsh(self, domain: str) -> Set[str]:
        r = self._get(f"https://crt.sh/?q=%.{domain}&output=json", timeout=30)
        if not r:
            return set()
        try:
            return _parse_crtsh_json(r.json(), domain)
        except Exception:
            return set()

    def hackertarget(self, domain: str) -> Set[str]:
        r = self._get(f"https://api.hackertarget.com/hostsearch/?q={domain}")
        if not r:
            return set()
        return _parse_hackertarget_text(r.text, domain)

    def bufferover(self, domain: str) -> Set[str]:
        subs = set()
        r = self._get(f"https://dns.bufferover.run/dns?q=.{domain}")
        if r:
            try:
                data = r.json()
                for rec in data.get("FDNS_A", []) + data.get("RDNS", []):
                    if domain in rec:
                        s = rec.split(",")[-1].strip().lower()
                        if s.endswith(f".{domain}"):
                            subs.add(s)
            except Exception:
                pass
        return subs

    # ── 4. AlienVault OTX ────────────────────────────────────────────────────
    def alienvault(self, domain: str) -> Set[str]:
        subs = set()
        page = 1
        while page <= 10:
            r = self._get(
                f"https://otx.alienvault.com/api/v1/indicators/domain/{domain}/passive_dns",
                params={"page": page, "limit": 100},
                timeout=20,
            )
            if not r:
                break
            try:
                data = r.json()
                recs = data.get("passive_dns", [])
                if not recs:
                    break
                for rec in recs:
                    h = rec.get("hostname", "").strip().lower()
                    if h.endswith(f".{domain}"):
                        subs.add(h)
                page += 1
                time.sleep(0.2)
            except Exception:
                break
        return subs

    # ── 5. RapidDNS ──────────────────────────────────────────────────────────
    def rapiddns(self, domain: str) -> Set[str]:
        subs = set()
        r = self._get(f"https://rapiddns.io/subdomain/{domain}?full=1&down=1", timeout=20)
        if r:
            for match in re.findall(r'[\w\-\.]+\.' + re.escape(domain), r.text):
                s = match.strip().lower()
                if s.endswith(f".{domain}"):
                    subs.add(s)
        return subs

    # ── 6. URLScan.io ────────────────────────────────────────────────────────
    def urlscan(self, domain: str) -> Set[str]:
        subs = set()
        r = self._get(
            "https://urlscan.io/api/v1/search/",
            params={"q": f"domain:{domain}", "size": 200},
            timeout=20,
        )
        if r:
            try:
                for res in r.json().get("results", []):
                    h = res.get("task", {}).get("domain", "").lower()
                    if h.endswith(f".{domain}"):
                        subs.add(h)
                    url = res.get("page", {}).get("url", "")
                    for m in re.findall(r'[\w\-]+\.' + re.escape(domain), url):
                        m = m.lower()
                        if m.endswith(f".{domain}"):
                            subs.add(m)
            except Exception:
                pass
        return subs

    # ── 7. Archive.org (Wayback CDX) ─────────────────────────────────────────
    def wayback(self, domain: str) -> Set[str]:
        subs = set()
        r = self._get(
            "https://web.archive.org/cdx/search/cdx",
            params={
                "url":      f"*.{domain}",
                "output":   "text",
                "fl":       "original",
                "collapse": "urlkey",
                "limit":    "10000",
            },
            timeout=35,
        )
        if r:
            for match in re.findall(r'[\w\-\.]+\.' + re.escape(domain), r.text):
                s = re.sub(r'^https?://', '', match.strip().lower()).split('/')[0]
                if s.endswith(f".{domain}"):
                    subs.add(s)
        return subs

    # ── 8. ThreatCrowd ───────────────────────────────────────────────────────
    def threatcrowd(self, domain: str) -> Set[str]:
        subs = set()
        r = self._get(
            "https://www.threatcrowd.org/searchApi/v2/domain/report/",
            params={"domain": domain},
            timeout=15,
        )
        if r:
            try:
                for s in r.json().get("subdomains", []):
                    s = s.strip().lower()
                    if s.endswith(f".{domain}"):
                        subs.add(s)
            except Exception:
                pass
        return subs

    # ── 9. Shodan (passive, no key) ───────────────────────────────────────────
    def shodan(self, domain: str) -> Set[str]:
        subs = set()
        r = self._get(
            f"https://internetdb.shodan.io/",
            timeout=15,
        )
        # Use Shodan's free subdomain search endpoint
        r2 = self._get(
            f"https://api.shodan.io/dns/domain/{domain}",
            params={"key": ""},
            timeout=15,
        )
        if r2:
            try:
                data = r2.json()
                for sub in data.get("subdomains", []):
                    full = f"{sub.lower()}.{domain}"
                    subs.add(full)
            except Exception:
                pass
        # Fallback: scrape search result
        r3 = self._get(f"https://www.shodan.io/search?query=hostname%3A{domain}",
                       timeout=15)
        if r3:
            for m in re.findall(r'[\w\-\.]+\.' + re.escape(domain), r3.text):
                s = m.strip().lower()
                if s.endswith(f".{domain}"):
                    subs.add(s)
        return subs

    # ── 10. VirusTotal (public, no key) ──────────────────────────────────────
    def virustotal(self, domain: str) -> Set[str]:
        subs = set()
        r = self._get(
            f"https://www.virustotal.com/vtapi/v2/domain/report",
            params={"apikey": "", "domain": domain},
            timeout=15,
        )
        if r:
            try:
                data = r.json()
                for s in data.get("subdomains", []):
                    s = s.strip().lower()
                    if s.endswith(f".{domain}"):
                        subs.add(s)
            except Exception:
                pass
        # Also try the public UI endpoint
        r2 = self._get(
            f"https://www.virustotal.com/ui/domains/{domain}/subdomains",
            params={"limit": "40"},
            timeout=15,
        )
        if r2:
            try:
                data = r2.json()
                for item in data.get("data", []):
                    s = item.get("id", "").strip().lower()
                    if s.endswith(f".{domain}"):
                        subs.add(s)
            except Exception:
                pass
        return subs

    # ── 11. SecurityTrails (public endpoint) ─────────────────────────────────
    def securitytrails(self, domain: str) -> Set[str]:
        subs = set()
        r = self._get(
            f"https://securitytrails.com/list/apex_domain/{domain}",
            timeout=15,
        )
        if r:
            for m in re.findall(r'[\w\-\.]+\.' + re.escape(domain), r.text):
                s = m.strip().lower()
                if s.endswith(f".{domain}"):
                    subs.add(s)
        return subs

    # ── Source registry ───────────────────────────────────────────────────────
    def all_sources(self) -> Dict[str, Any]:
        return {
            "crt.sh":          self.crtsh,
            "HackerTarget":    self.hackertarget,
            "BufferOver":      self.bufferover,
            "AlienVault":      self.alienvault,
            "RapidDNS":        self.rapiddns,
            "URLScan.io":      self.urlscan,
            "Archive.org":     self.wayback,
            "ThreatCrowd":     self.threatcrowd,
            "Shodan":          self.shodan,
            "VirusTotal":      self.virustotal,
            "SecurityTrails":  self.securitytrails,
        }
