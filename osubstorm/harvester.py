from .deps import Dict, List, Optional, REQUESTS_OK, Set, queue, sys, threading
from .help import err, nfo, section, src_line, src_problem
from .session import make_session
from .sources import SourceError, Sources, missing_key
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
        # per source: number of names, or the reason why it gave none
        self.report: Dict[str, object] = {}
        self.found_by: Dict[str, List[str]] = {}

    def harvest(self, domain: str,
                source_names: Optional[List[str]] = None,
                verbose: bool = True) -> Set[str]:
        """Ask the sources, each one once and all at the same time."""
        chosen = {k: v for k, v in self.sources.all_sources().items()
                  if not source_names or k in source_names}
        self.report, self.found_by = {}, {}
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

        answers: "queue.Queue" = queue.Queue()

        def ask(name, fn):
            try:
                answers.put((name, fn(domain)))
            except SourceError as e:
                answers.put((name, str(e)))
            except Exception as e:      # an answer of unexpected form
                answers.put((name, f"unexpected answer ({type(e).__name__})"))

        waiting = set()
        for name, fn in chosen.items():
            key = missing_key(name)
            if key:
                self.report[name] = f"skipped, needs a key in ${key}"
                continue
            waiting.add(name)
            # daemon: Ctrl+C does not wait for a slow source
            threading.Thread(target=ask, args=(name, fn), daemon=True).start()

        while waiting:
            if verbose and sys.stdout.isatty():
                print("  " + color("│  ", C.YELLOW) +
                      color(f"  waiting for {', '.join(sorted(waiting))}"[:60].ljust(60), C.DIM + C.CYAN), end="\r", flush=True)
            name, found = answers.get()
            waiting.discard(name)
            if isinstance(found, str):
                self.report[name] = found
                if verbose:
                    src_problem(name, found)
                continue
            new = found - all_subs
            all_subs |= found
            self.report[name] = len(found)
            for sub in found:
                self.found_by.setdefault(sub, []).append(name)
            if verbose:
                src_line(name, len(new), len(found), len(all_subs))
        if verbose:
            for name in chosen:
                if missing_key(name):
                    src_problem(name, str(self.report[name]))
        return all_subs

    def failed(self) -> List[str]:
        """Sources that were asked and gave no usable answer."""
        return [n for n, v in self.report.items() if isinstance(v, str) and not v.startswith("skipped")]

    def harvest_single_source(self, domain: str, name: str) -> Set[str]:
        nfo(f"Querying {name} for {domain} ...")
        found = self.harvest(domain, [name], verbose=False)
        if isinstance(self.report.get(name), str):
            err(f"{name}: {self.report[name]}")
        return found
