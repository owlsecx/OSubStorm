from .deps import List, Path, argparse
from .compare import compare_harvests, load_harvest, print_changes, save_changes
from .constants import VERSION
from .export import FORMATS, save_text
from .harvester import Harvester
from .help import err, nfo, warn
from .modules import harvest_domain, merge_documents, print_multi_summary, show_whois
from .session import action_self_test, clean_domain
from .sources import missing_key, pick_sources


# ══════════════════════════════════════════════════════════════════════════════
#   COMMAND LINE
# ══════════════════════════════════════════════════════════════════════════════


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="OSubStorm", description="Passive Subdomain Harvester — owlsec.org",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""examples:
  OSubStorm example.com
  OSubStorm example.com --deep -o monday.json
  OSubStorm example.com --deep --baseline monday.json -o changes.html
  OSubStorm --file domains.txt --sources crt.sh,certspotter -o names.txt
  OSubStorm --compare monday.json friday.json
  OSubStorm --whois example.com

Without arguments the menu opens. Some sources need a key of your own in the
environment; --list-sources names them.
Exit status: 0 = done, 1 = error, 2 = wrong use, 3 = a comparison found changes.""")
    p.add_argument("domain", nargs="*", help="domain(s) to harvest")
    p.add_argument("--file", metavar="FILE", help="read domains from a text file, one per line")
    p.add_argument("--sources", metavar="A,B", help="ask only these sources")
    p.add_argument("--deep", action="store_true", help="look the names up in DNS and open them by HTTP")
    p.add_argument("--resolve", action="store_true", help="look the names up in DNS only")
    p.add_argument("--limit", type=int, default=500, metavar="N", help="with --deep/--resolve: at most N names (500)")
    p.add_argument("-o", "--output", metavar="FILE", help="save the result: .txt .json .csv or .html")
    p.add_argument("--baseline", metavar="OLD.json", help="harvest, then show what changed since a saved harvest")
    p.add_argument("--compare", nargs=2, metavar=("OLD.json", "NEW.json"), help="compare two saved harvests")
    p.add_argument("--whois", metavar="DOMAIN", help="registration data of a domain")
    p.add_argument("--list-sources", action="store_true", help="show the sources and their keys")
    p.add_argument("--self-test", action="store_true", help="Offline sandboxed self-test (no network)")
    p.add_argument("--version", action="version", version=f"OSubStorm {VERSION} — owlsec.org")
    return p


def _read_domains(args) -> List[str]:
    """Domains of the command line and of --file; raises ValueError."""
    words = list(args.domain)
    if args.file:
        try:
            text = Path(args.file).expanduser().read_text(encoding="utf-8-sig", errors="replace")
        except OSError as e:
            raise ValueError(f"cannot read {args.file}: {e.strerror or e}") from e
        words += [w for line in text.splitlines() for w in line.split("#")[0].split()]
    domains = []
    for word in words:
        domain = clean_domain(word)
        if domain:
            domains.append(domain)
        else:
            warn(f"skipped, no domain: {word}")
    if not domains:
        raise ValueError("no domain given")
    return list(dict.fromkeys(domains))


def run_cli(argv: List[str]) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.output and Path(args.output).suffix.lower() not in FORMATS:
        parser.error("--output needs a name ending in .txt, .json, .csv or .html")
    if args.limit < 1:
        parser.error("--limit must be above zero")
    if args.self_test:
        return action_self_test()
    if args.list_sources:
        for name in Harvester().sources.all_sources():
            key = missing_key(name)
            print(f"{name:<16}{f'needs a key in ${key}' if key else 'ready'}")
        return 0
    if args.whois:
        domain = clean_domain(args.whois)
        return 0 if domain and show_whois(domain) else 1

    def finish(old, new) -> int:
        changes = compare_harvests(old, new)
        print_changes(changes)
        if args.output and not save_changes(changes, args.output):
            return 1
        return 3 if changes["changes"] else 0

    try:
        if args.compare:
            return finish(load_harvest(args.compare[0]), load_harvest(args.compare[1]))
        if not args.domain and not args.file:
            parser.error("give a domain, --file, --compare or --whois")
        baseline = load_harvest(args.baseline) if args.baseline else None
        names = pick_sources([s for s in args.sources.split(",") if s.strip()], list(Harvester().sources.all_sources())) \
            if args.sources else None
        docs = [harvest_domain(d, names, args.deep or args.resolve, args.deep, args.limit) for d in _read_domains(args)]
    except ValueError as e:
        err(str(e))
        return 1
    if len(docs) > 1:
        print_multi_summary(docs)
    doc = merge_documents(docs)
    if baseline:
        return finish(baseline, doc)
    if args.output:
        if not save_text(args.output, FORMATS[Path(args.output).suffix.lower()](doc)):
            return 1
        nfo(f"Saved → {args.output}")
    # nothing found because nobody answered is a failure
    asked = [v for v in doc["sources"].values() if not str(v).startswith("skipped")]
    return 1 if not doc["total"] and all(isinstance(v, str) for v in asked) else 0
