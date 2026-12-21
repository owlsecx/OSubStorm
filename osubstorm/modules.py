

from .deps import Dict, List, Optional, Set, datetime, threading, time
from .dns import resolve_batch
from .export import run_export
from .harvester import Harvester
from .help import err, nfo, ok, print_header, prompt, row, section, tip, warn
from .history import _history, _save_to_history, _session
from .http_probe import probe_batch
from .progress import SPIN_CHARS, spinner_run
from .results import display_results, print_summary
from .session import make_session
from .sources import Sources
from .ui import C, color
from .whois import whois_lookup
from .wildcard import detect_wildcard

# ══════════════════════════════════════════════════════════════════════════════
#   DOMAIN INPUT HELPER
# ══════════════════════════════════════════════════════════════════════════════

def _ask_domain() -> Optional[str]:
    d = prompt("Target domain (e.g. example.com): ").lower()
    if not d:
        err("No domain entered"); return None
    if d.startswith("http"):
        d = d.split("//")[-1].split("/")[0]
    d = d.strip("/").strip()
    if "." not in d:
        err("Invalid domain format"); return None
    return d


def _ask_sources(harvester: "Harvester") -> Optional[List[str]]:
    """Let user pick a subset of sources; returns None = all sources."""
    all_src = list(harvester.sources.all_sources().keys())
    section("Source Selection")
    for i, n in enumerate(all_src):
        print("  " + color(f"[{i:2}]", C.CYAN) + "  " + color(n, C.WHITE))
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
#   MODULE: QUICK HARVEST
# ══════════════════════════════════════════════════════════════════════════════

def module_quick_harvest():
    print_header("Quick Harvest", "All sources — passive enumeration")

    domain = _ask_domain()
    if not domain:
        return

    # Wildcard check
    nfo("Checking for wildcard DNS ...")
    wildcard_ip = detect_wildcard(domain)
    if wildcard_ip:
        warn(f"Wildcard DNS detected: *.{domain} → {wildcard_ip}")
        warn("Results may include false positives!")
    else:
        ok("No wildcard DNS detected")

    harvester = Harvester()
    t0   = time.time()
    subs = harvester.harvest(domain, verbose=True)
    elapsed = time.time() - t0

    sorted_subs = sorted(subs)
    display_results(sorted_subs)
    print_summary(domain, subs, elapsed, wildcard_ip=wildcard_ip)

    _session.update({
        "domain": domain, "subs": subs, "dns_map": None,
        "http_map": None, "elapsed": elapsed,
        "wildcard_ip": wildcard_ip,
        "timestamp": datetime.now().isoformat(),
    })
    _save_to_history()

    # Auto-export prompt
    print()
    ch = prompt("Export results now? [Y/n]: ").lower()
    if ch != "n":
        run_export(domain, sorted_subs)


# ══════════════════════════════════════════════════════════════════════════════
#   MODULE: DEEP HARVEST
# ══════════════════════════════════════════════════════════════════════════════

def module_deep_harvest():
    print_header("Deep Harvest", "Sources + DNS Resolve + HTTP Probe")

    domain = _ask_domain()
    if not domain:
        return

    # Wildcard check
    nfo("Checking for wildcard DNS ...")
    wildcard_ip = detect_wildcard(domain)
    if wildcard_ip:
        warn(f"Wildcard DNS detected: *.{domain} → {wildcard_ip}")
    else:
        ok("No wildcard DNS detected")

    section("Probe Settings")
    max_probe_s = prompt("Max subdomains to DNS/HTTP probe [500]: ")
    max_probe   = int(max_probe_s) if max_probe_s.isdigit() else 500

    harvester = Harvester()
    t0   = time.time()
    subs = harvester.harvest(domain, verbose=True)

    sorted_subs = sorted(subs)
    probe_targets = sorted_subs[:max_probe]

    # ── DNS Resolution ────────────────────────────────────────────────────────
    section("DNS Resolution")
    nfo(f"Resolving {len(probe_targets)} subdomains ...")
    dns_done  = [None]
    done_flag = threading.Event()

    def _dns():
        dns_done[0] = resolve_batch(probe_targets)
        done_flag.set()

    t = threading.Thread(target=_dns, daemon=True)
    t.start()
    idx = 0
    while not done_flag.is_set():
        print(color(f"  [{SPIN_CHARS[idx % len(SPIN_CHARS)]}] ", C.CYAN) +
              color("Resolving ...", C.DIM), end="\r", flush=True)
        time.sleep(0.1)
        idx += 1
    print(" " * 30, end="\r")
    t.join()

    dns_map = dns_done[0]
    alive   = sum(1 for v in dns_map.values() if v)
    ok(f"DNS: {alive}/{len(probe_targets)} resolved")

    # ── HTTP Probe ────────────────────────────────────────────────────────────
    http_map = None
    do_http  = prompt(f"HTTP probe {alive} live hosts? [Y/n]: ").lower()
    if do_http != "n":
        alive_subs = [s for s in probe_targets if dns_map.get(s)]
        if not alive_subs:
            warn("No live hosts to probe")
        else:
            section("HTTP Probing")
            nfo(f"Probing {len(alive_subs)} hosts ...")
            http_done = [None]
            done_flag2 = threading.Event()

            def _http():
                http_done[0] = probe_batch(alive_subs, harvester.session)
                done_flag2.set()

            t2 = threading.Thread(target=_http, daemon=True)
            t2.start()
            idx = 0
            while not done_flag2.is_set():
                print(color(f"  [{SPIN_CHARS[idx % len(SPIN_CHARS)]}] ", C.CYAN) +
                      color("Probing HTTP ...", C.DIM), end="\r", flush=True)
                time.sleep(0.1)
                idx += 1
            print(" " * 30, end="\r")
            t2.join()
            http_map   = http_done[0]
            http_alive = sum(1 for v in http_map.values() if v)
            ok(f"HTTP: {http_alive}/{len(alive_subs)} responding")

    elapsed = time.time() - t0
    display_results(sorted_subs, dns_map=dns_map, http_map=http_map)
    print_summary(domain, subs, elapsed, dns_map, http_map, wildcard_ip)

    _session.update({
        "domain": domain, "subs": subs,
        "dns_map": dns_map, "http_map": http_map,
        "elapsed": elapsed, "wildcard_ip": wildcard_ip,
        "timestamp": datetime.now().isoformat(),
    })
    _save_to_history()

    print()
    ch = prompt("Export results now? [Y/n]: ").lower()
    if ch != "n":
        run_export(domain, sorted_subs, dns_map, http_map)


# ══════════════════════════════════════════════════════════════════════════════
#   MODULE: SOURCE SELECT
# ══════════════════════════════════════════════════════════════════════════════

def module_source_select():
    print_header("Source Select Harvest", "Choose specific sources to query")

    harvester = Harvester()
    selected  = _ask_sources(harvester)

    domain = _ask_domain()
    if not domain:
        return

    t0   = time.time()
    subs = harvester.harvest(domain, source_names=selected, verbose=True)
    elapsed = time.time() - t0

    sorted_subs = sorted(subs)
    display_results(sorted_subs)
    print_summary(domain, subs, elapsed)

    _session.update({
        "domain": domain, "subs": subs,
        "dns_map": None, "http_map": None,
        "elapsed": elapsed, "wildcard_ip": None,
        "timestamp": datetime.now().isoformat(),
    })
    _save_to_history()

    print()
    ch = prompt("Export results now? [Y/n]: ").lower()
    if ch != "n":
        run_export(domain, sorted_subs)


# ══════════════════════════════════════════════════════════════════════════════
#   MODULE: SINGLE SOURCE
# ══════════════════════════════════════════════════════════════════════════════

def module_single_source():
    print_header("Single Source Query", "Query one specific data source")

    sources = Sources(make_session()).all_sources()
    section("Available Sources")
    names = list(sources.keys())
    for i, n in enumerate(names):
        print("  " + color(f"[{i:2}]", C.CYAN) +
              "  " + color(n, C.WHITE))

    ch = prompt("Select source #: ")
    if not ch.isdigit() or int(ch) >= len(names):
        err("Invalid selection"); return
    src_name = names[int(ch)]

    domain = _ask_domain()
    if not domain:
        return

    harvester = Harvester()
    t0    = time.time()
    subs  = harvester.harvest_single_source(domain, src_name)
    elapsed = time.time() - t0

    sorted_subs = sorted(subs)
    display_results(sorted_subs)
    print_summary(domain, subs, elapsed)

    if subs:
        _session.update({
            "domain": domain, "subs": subs,
            "dns_map": None, "http_map": None,
            "elapsed": elapsed, "wildcard_ip": None,
            "timestamp": datetime.now().isoformat(),
        })
        _save_to_history()
        print()
        ch2 = prompt("Export results now? [Y/n]: ").lower()
        if ch2 != "n":
            run_export(domain, sorted_subs)


# ══════════════════════════════════════════════════════════════════════════════
#   MODULE: MULTI-DOMAIN
# ══════════════════════════════════════════════════════════════════════════════

def module_multi_domain():
    print_header("Multi-Domain Harvest", "Batch enumeration across multiple targets")

    nfo("Enter domains one per line — press Enter with empty line to start")
    section("Target Domains")
    domains = []
    while True:
        d = prompt(f"Domain #{len(domains)+1} (Enter when done): ").lower()
        if not d:
            break
        if d.startswith("http"):
            d = d.split("//")[-1].split("/")[0]
        d = d.strip("/")
        if "." in d:
            domains.append(d)
        else:
            warn(f"Skipped invalid domain: {d}")

    if not domains:
        warn("No domains entered"); return

    harvester  = Harvester()
    grand: Dict[str, Set[str]] = {}

    for domain in domains:
        print()
        print(color("  " + "─" * 62, C.CYAN))
        nfo(f"Harvesting: {color(domain, C.BOLD + C.CYAN)}")
        t0   = time.time()
        subs = harvester.harvest(domain, verbose=True)
        elapsed = time.time() - t0
        grand[domain] = subs
        ok(f"{domain}: {len(subs)} subdomains in {elapsed:.1f}s")

    section("Multi-Domain Summary")
    print("  " + color("│  ", C.YELLOW) +
          color("Domain".ljust(36), C.DIM + C.BOLD) +
          color("Subdomains", C.DIM + C.BOLD))
    print("  " + color("│  ", C.YELLOW) + color("─" * 46, C.DIM))
    for d, s in grand.items():
        cnt_clr = C.LIME if s else C.DIM
        print("  " + color("│  ", C.YELLOW) +
              color(d[:34].ljust(36), C.WHITE) +
              color(str(len(s)), cnt_clr))
    total_unique = len(set(s for ss in grand.values() for s in ss))
    print("  " + color("│  ", C.YELLOW) +
          color("Total unique".ljust(36), C.BOLD + C.CYAN) +
          color(str(total_unique), C.BOLD + C.LIME))

    # Combined export
    print()
    ch = prompt("Export combined results? [Y/n]: ").lower()
    if ch != "n":
        all_subs = sorted(set(s for ss in grand.values() for s in ss))
        run_export("multi-domain", all_subs)


# ══════════════════════════════════════════════════════════════════════════════
#   MODULE: WHOIS LOOKUP
# ══════════════════════════════════════════════════════════════════════════════

def module_whois():
    print_header("Whois / RDAP Lookup", "Domain registration intelligence")

    domain = _ask_domain()
    if not domain:
        return

    nfo(f"Querying RDAP for {domain} ...")
    data = spinner_run(f"Fetching whois for {domain}", whois_lookup, domain)

    section("Whois Results")
    if "error" in data:
        err(f"RDAP error: {data['error']}")
    else:
        fields = [
            ("Registrar",    "registrar"),
            ("Handle",       "handle"),
            ("Status",       "status"),
            ("Registered",   "registered"),
            ("Expires",      "expires"),
            ("Updated",      "updated"),
            ("Nameservers",  "nameservers"),
        ]
        for label, key in fields:
            val = data.get(key, "N/A")
            clr = C.LIME if val and val != "N/A" else C.DIM
            row(label, val, val_color=clr)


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

    domain      = _session["domain"]
    sorted_subs = sorted(_session["subs"])
    run_export(domain, sorted_subs,
               _session.get("dns_map"),
               _session.get("http_map"))
