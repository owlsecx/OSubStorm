

from .deps import Dict, List, Optional, REQUESTS_OK, Set, sys, time
from .help import err, nfo, section, src_line
from .session import make_session
from .sources import Sources
from .ui import C, color

# ══════════════════════════════════════════════════════════════════════════════
#   CORE HARVESTER
# ══════════════════════════════════════════════════════════════════════════════

class Harvester:

    def __init__(self):
        if not REQUESTS_OK:
            err("requests not installed — run: pip install requests")
            sys.exit(1)
        self.session = make_session()
        self.sources = Sources(self.session)

    def harvest(self, domain: str,
                source_names: Optional[List[str]] = None,
                verbose: bool = True) -> Set[str]:
        all_sources = self.sources.all_sources()
        if source_names:
            all_sources = {k: v for k, v in all_sources.items()
                           if k in source_names}

        all_subs: Set[str] = set()
        if verbose:
            section("Harvesting Sources")
            print("  " + color("│  ", C.YELLOW) +
                  color("Source".ljust(18), C.DIM + C.BOLD) +
                  color("New".ljust(8), C.DIM + C.BOLD) +
                  color("Src Total".ljust(12), C.DIM + C.BOLD) +
                  color("Cumulative", C.DIM + C.BOLD))
            print("  " + color("│  ", C.YELLOW) +
                  color("─" * 50, C.DIM))

        src_stats: Dict[str, int] = {}
        for name, fn in all_sources.items():
            if verbose:
                print("  " + color("│  ", C.YELLOW) +
                      color(f"  {name}...", C.DIM + C.CYAN), end="\r", flush=True)
            try:
                found = fn(domain)
            except Exception:
                found = set()
            new = found - all_subs
            all_subs |= found
            src_stats[name] = len(found)
            if verbose:
                src_line(name, len(new), len(found), len(all_subs))
            time.sleep(0.4)

        return all_subs

    def harvest_single_source(self, domain: str, name: str) -> Set[str]:
        fn = self.sources.all_sources().get(name)
        if not fn:
            err(f"Unknown source: {name}")
            return set()
        nfo(f"Querying {name} for {domain} ...")
        try:
            return fn(domain)
        except Exception as e:
            err(f"{name} error: {e}")
            return set()
