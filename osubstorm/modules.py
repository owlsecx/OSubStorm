from .deps import Dict, List, Optional, datetime, time
from .compare import CHANGE_FORMATS, compare_harvests, load_harvest, print_changes
from .dns import dangling_cnames, resolve_batch
from .export import make_document, run_export
from .harvester import Harvester
from .help import err, nfo, ok, print_header, prompt, row, section, tip, warn
from .history import _history, _save_to_history, _session
from .http_probe import probe_batch
from .progress import spinner_run
from .results import display_results, print_summary
from .session import clean_domain
from .sources import missing_key
from .ui import C, color
from .whois import whois_lookup
from .wildcard import detect_wildcard

# ══════════════════════════════════════════════════════════════════════════════
#   DOMAIN INPUT HELPER
# ══════════════════════════════════════════════════════════════════════════════

def _ask_domain() -> Optional[str]:
    d = prompt("Target domain (e.g. example.com): ")
    if not d:
        err("No domain entered"); return None
    domain = clean_domain(d)
    if not domain:
        err("Invalid domain format")
    return domain


def _ask_sources(harvester: "Harvester") -> Optional[List[str]]:
    """Let user pick a subset of sources; returns None = all sources."""
    all_src = list(harvester.sources.all_sources().keys())
    section("Source Selection")
    for i, n in enumerate(all_src):
        print("  " + color(f"[{i:2}]", C.CYAN) + "  " + color(n, C.WHITE) +
              color(f"  needs ${missing_key(n)}" if missing_key(n) else "", C.DIM))
    print("  " + color("[A ]", C.LIME) + "  " + color("All sources (default)", C.DIM))
    print()
    ch = prompt("Enter source numbers (e.g. 0,2,5) or A for all: ").upper()
    if ch in ("", "A"):
        return None
    selected = []
    for part in ch.split(","):
        part = part.strip()
        if part.isdigit() and int(part) < len(all_src):
            selected.append(all_src[int(part)])
    if not selected:
        warn("No valid sources selected — using all")
        return None
    return selected


# ══════════════════════════════════════════════════════════════════════════════
#   ONE HARVEST  (used by the menu and the command line)
# ══════════════════════════════════════════════════════════════════════════════

def harvest_domain(domain: str, source_names: Optional[List[str]] = None, resolve: bool = False,
                   probe=False, limit: int = 500, verbose: bool = True) -> Dict:
    """Harvest, look up, show and remember one domain; returns its document.
    probe may be a function that is asked how many live hosts there are."""
    wildcard_ip = None
    if resolve or not source_names:
        wildcard_ip = detect_wildcard(domain)
        if wildcard_ip:
            warn(f"Wildcard DNS detected: *.{domain} → {wildcard_ip}")
            warn("Every name gets an address, also names that do not exist.")
        elif verbose:
            ok("No wildcard DNS detected")

    harvester = Harvester()
    t0   = time.time()
    subs = harvester.harvest(domain, source_names, verbose)
    sorted_subs = sorted(subs)
    dns_map = http_map = None
    hints: Dict[str, str] = {}
    if resolve and sorted_subs:
        targets = sorted_subs[:limit]
        if len(sorted_subs) > limit:
            warn(f"Only the first {limit} of {len(sorted_subs)} names are looked up")
        section("DNS Resolution")
        dns_map = spinner_run(f"Resolving {len(targets)} subdomains ...", resolve_batch, targets)
        alive = [s for s in targets if dns_map.get(s)]
        ok(f"DNS: {len(alive)}/{len(targets)} resolved")
        hints = spinner_run("Checking CNAME records ...", dangling_cnames, [s for s in targets if not dns_map.get(s)])
        if alive and (probe(len(alive)) if callable(probe) else probe):
            section("HTTP Probing")
            http_map = spinner_run(f"Probing {len(alive)} hosts ...", probe_batch, alive, harvester.session)
            ok(f"HTTP: {sum(1 for v in http_map.values() if v)}/{len(alive)} responding")

    elapsed = time.time() - t0
    if verbose:
        display_results(sorted_subs, dns_map=dns_map, http_map=http_map)
        print_summary(domain, subs, elapsed, dns_map, http_map, wildcard_ip, harvester.failed(), hints,
                      checked=resolve or not source_names)
    _session.update({
        "domain": domain, "subs": subs, "dns_map": dns_map, "http_map": http_map,
        "hints": hints, "sources": dict(harvester.report), "found_by": dict(harvester.found_by),
        "elapsed": elapsed, "wildcard_ip": wildcard_ip,
        "timestamp": datetime.now().isoformat(),
    })
    _save_to_history()
    return session_document()


def session_document() -> Dict:
    return make_document(_session["domain"], sorted(_session["subs"]), _session["dns_map"], _session["http_map"],
                         _session["hints"], _session["sources"], _session["found_by"])


def merge_documents(docs: List[Dict]) -> Dict:
    """One document for several domains."""
    if len(docs) == 1:
        return docs[0]
    entries = {e["subdomain"]: e for d in docs for e in d["subdomains"]}
    sources: Dict = {}
    for d in docs:
        for name, value in d["sources"].items():
            # a source that failed once is not complete for the whole
            if isinstance(value, str) or isinstance(sources.get(name), str):
                sources[name] = value if isinstance(value, str) else sources[name]
            else:
                sources[name] = sources.get(name, 0) + value
    return {**docs[0], "domain": ", ".join(d["domain"] for d in docs), "total": len(entries), "sources": sources,
            "subdomains": [entries[k] for k in sorted(entries)]}


def _ask_export(doc: Dict, name: str) -> None:
    if not doc["subdomains"]:
        return
    print()
    if prompt("Export results now? [Y/n]: ").lower() != "n":
        run_export(doc, name)


# ══════════════════════════════════════════════════════════════════════════════
#   MODULE: QUICK HARVEST
# ══════════════════════════════════════════════════════════════════════════════

def module_quick_harvest():
    print_header("Quick Harvest", "All sources — passive enumeration")
    domain = _ask_domain()
    if domain:
        _ask_export(harvest_domain(domain), domain)


# ══════════════════════════════════════════════════════════════════════════════
#   MODULE: DEEP HARVEST
# ══════════════════════════════════════════════════════════════════════════════

def module_deep_harvest():
    print_header("Deep Harvest", "Sources + DNS Resolve + HTTP Probe")
    domain = _ask_domain()
    if not domain:
        return
    limit = prompt("Max subdomains to DNS/HTTP probe [500]: ")
    doc = harvest_domain(domain, resolve=True, limit=int(limit) if limit.isdigit() and int(limit) else 500,
                         probe=lambda n: prompt(f"HTTP probe {n} live hosts? [Y/n]: ").lower() != "n")
    _ask_export(doc, domain)


# ══════════════════════════════════════════════════════════════════════════════
#   MODULE: SOURCE SELECT
# ══════════════════════════════════════════════════════════════════════════════

def module_source_select():
    print_header("Source Select Harvest", "Choose specific sources to query")
    selected = _ask_sources(Harvester())
    domain   = _ask_domain()
    if domain:
        _ask_export(harvest_domain(domain, selected), domain)


# ══════════════════════════════════════════════════════════════════════════════
#   MODULE: SINGLE SOURCE
# ══════════════════════════════════════════════════════════════════════════════

def module_single_source():
    print_header("Single Source Query", "Query one specific data source")
    names = list(Harvester().sources.all_sources())
    section("Available Sources")
    for i, n in enumerate(names):
        print("  " + color(f"[{i:2}]", C.CYAN) +
              "  " + color(n, C.WHITE) +
              color(f"  needs ${missing_key(n)}" if missing_key(n) else "", C.DIM))
    ch = prompt("Select source #: ")
    if not ch.isdigit() or int(ch) >= len(names):
        err("Invalid selection"); return
    domain = _ask_domain()
    if domain:
        _ask_export(harvest_domain(domain, [names[int(ch)]]), domain)


# ══════════════════════════════════════════════════════════════════════════════
#   MODULE: MULTI-DOMAIN
# ══════════════════════════════════════════════════════════════════════════════

def module_multi_domain():
    print_header("Multi-Domain Harvest", "Batch enumeration across multiple targets")
    nfo("Enter domains one per line — press Enter with empty line to start")
    section("Target Domains")
    domains: List[str] = []
    while True:
        d = prompt(f"Domain #{len(domains)+1} (Enter when done): ")
        if not d:
            break
        domain = clean_domain(d)
        if not domain:
            warn(f"Skipped invalid domain: {d}")
        elif domain not in domains:
            domains.append(domain)
    if not domains:
        warn("No domains entered"); return

    docs = []
    for domain in domains:
        print()
        print(color("  " + "─" * 62, C.CYAN))
        nfo(f"Harvesting: {color(domain, C.BOLD + C.CYAN)}")
        docs.append(harvest_domain(domain))
    print_multi_summary(docs)
    _ask_export(merge_documents(docs), "multi-domain")


def print_multi_summary(docs: List[Dict]) -> None:
    section("Multi-Domain Summary")
    print("  " + color("│  ", C.YELLOW) +
          color("Domain".ljust(36), C.DIM + C.BOLD) +
          color("Subdomains", C.DIM + C.BOLD))
    print("  " + color("│  ", C.YELLOW) + color("─" * 46, C.DIM))
    for d in docs:
        print("  " + color("│  ", C.YELLOW) +
              color(d["domain"][:34].ljust(36), C.WHITE) +
              color(str(d["total"]), C.LIME if d["total"] else C.DIM))
    print("  " + color("│  ", C.YELLOW) +
          color("Total unique".ljust(36), C.BOLD + C.CYAN) +
          color(str(merge_documents(docs)["total"]), C.BOLD + C.LIME))


# ══════════════════════════════════════════════════════════════════════════════
#   MODULE: WHOIS LOOKUP
# ══════════════════════════════════════════════════════════════════════════════

def module_whois():
    print_header("Whois / RDAP Lookup", "Domain registration intelligence")
    domain = _ask_domain()
    if domain:
        show_whois(domain)


def show_whois(domain: str) -> bool:
    data = spinner_run(f"Fetching whois for {domain}", whois_lookup, domain)
    section("Whois Results")
    if "error" in data:
        err(f"RDAP: {data['error']}")
        return False
    for label, key in [("Domain", "domain"), ("Registrar", "registrar"), ("Handle", "handle"), ("Status", "status"),
                       ("Registered", "registered"), ("Expires", "expires"), ("Updated", "updated"),
                       ("Nameservers", "nameservers")]:
        val = data.get(key, "N/A")
        row(label, val, val_color=C.LIME if val != "N/A" else C.DIM)
    return True


# ══════════════════════════════════════════════════════════════════════════════
#   MODULE: SESSION HISTORY
# ══════════════════════════════════════════════════════════════════════════════

def module_history():
    print_header("Session History", "Past harvest summaries this run")

    if not _history:
        warn("No previous sessions — run a harvest first")
        return

    section(f"History  [{len(_history)} sessions]")
    print("  " + color("│  ", C.YELLOW) +
          color("#".ljust(4), C.DIM + C.BOLD) +
          color("Domain".ljust(36), C.DIM + C.BOLD) +
          color("Subs".ljust(8), C.DIM + C.BOLD) +
          color("DNS".ljust(8), C.DIM + C.BOLD) +
          color("HTTP".ljust(8), C.DIM + C.BOLD) +
          color("Time", C.DIM + C.BOLD))
    print("  " + color("│  ", C.YELLOW) + color("─" * 64, C.DIM))

    for i, h in enumerate(_history, 1):
        print("  " + color("│  ", C.YELLOW) +
              color(f"{i:<4}", C.DIM) +
              color(h["domain"][:34].ljust(36), C.WHITE) +
              color(str(h["total"]).ljust(8),   C.LIME) +
              color(str(h.get("dns_alive","—")).ljust(8),  C.CYAN) +
              color(str(h.get("http_alive","—")).ljust(8), C.CYAN) +
              color(f"{h['elapsed']:.1f}s",     C.DIM))

    if _session["domain"]:
        print()
        tip(f"Current active session: {_session['domain']} "
            f"({len(_session['subs'])} subs)")


# ══════════════════════════════════════════════════════════════════════════════
#   MODULE: EXPORT LAST SESSION
# ══════════════════════════════════════════════════════════════════════════════

def module_export():
    print_header("Export Last Session", "Save results in your chosen format")
    if not _session["subs"] or not _session["domain"]:
        warn("No session data — run a harvest first")
        return
    run_export(session_document(), _session["domain"])


# ══════════════════════════════════════════════════════════════════════════════
#   MODULE: COMPARE
# ══════════════════════════════════════════════════════════════════════════════

def module_compare():
    print_header("Compare Two Harvests", "What is new, what is gone")
    nfo("Both files are JSON reports saved by OSubStorm")
    old, new = (prompt(f"{name} harvest: ").strip("'\"") for name in ("Older", "Newer"))
    try:
        changes = compare_harvests(load_harvest(old), load_harvest(new))
    except ValueError as e:
        err(str(e)); return
    print_changes(changes)
    if changes["changes"] and prompt("Export the comparison? [y/N]: ").lower() == "y":
        run_export(changes, "comparison", CHANGE_FORMATS)
