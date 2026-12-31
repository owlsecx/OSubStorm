from .deps import Dict, List, Path, datetime, html, json
from .constants import SITE, TOOL_NAME, VERSION
from .export import save_text, table_to_csv
from .help import nfo, ok, section, warn
from .htmlkit import html_chip, html_page, html_search, html_table, html_tiles
from .ui import C, color


# ══════════════════════════════════════════════════════════════════════════════
#   COMPARISON OF TWO HARVESTS
# ══════════════════════════════════════════════════════════════════════════════


def load_harvest(path: str) -> Dict:
    """A saved JSON harvest; raises ValueError with the reason."""
    try:
        doc = json.loads(Path(path).expanduser().read_text(encoding="utf-8"))
    except OSError as e:
        raise ValueError(f"cannot read {path}: {e.strerror or e}") from e
    except ValueError as e:
        raise ValueError(f"{path}: not valid JSON") from e
    if not isinstance(doc, dict) or doc.get("tool") != TOOL_NAME or not isinstance(doc.get("subdomains"), list):
        raise ValueError(f"{path}: not a harvest saved by {TOOL_NAME}")
    return doc


def compare_harvests(old: Dict, new: Dict) -> Dict:
    """Changed names, and the sources that make the comparison uncertain."""
    a, b = ({e["subdomain"]: e for e in d["subdomains"]} for d in (old, new))
    rows = []

    def add(change, sub, was="", now=""):
        rows.append({"change": change, "subdomain": sub, "old": str(was), "new": str(now)})

    for sub in sorted(b.keys() - a.keys()):
        add("new", sub, "", b[sub].get("ip") or "")
    for sub in sorted(a.keys() & b.keys()):
        for key, label in (("ip", "address"), ("http_status", "HTTP status")):
            # only what both harvests looked up
            if key in a[sub] and key in b[sub] and a[sub][key] != b[sub][key]:
                add(label, sub, a[sub][key] or "none", b[sub][key] or "none")
    for sub in sorted(a.keys() - b.keys()):
        add("gone", sub, a[sub].get("ip") or "", "")

    def answered(doc):
        return {n for n, v in (doc.get("sources") or {}).items() if isinstance(v, int)}
    return {"tool": TOOL_NAME, "version": VERSION, "generated": datetime.now().isoformat(timespec="seconds"),
            "domain": new.get("domain", ""), "changes": rows,
            "only_in_old": sorted(answered(old) - answered(new)), "only_in_new": sorted(answered(new) - answered(old))}


def _notes(doc: Dict) -> List[str]:
    notes = []
    if doc["only_in_old"]:
        notes.append(f"{', '.join(doc['only_in_old'])} answered only the older harvest: "
                     "\"gone\" can mean just that.")
    if doc["only_in_new"]:
        notes.append(f"{', '.join(doc['only_in_new'])} answered only the newer harvest: "
                     "\"new\" names may be older.")
    return notes


_COLORS = {"new": C.LIME, "gone": C.RED}


def print_changes(doc: Dict) -> None:
    section(f"Changes  [{len(doc['changes'])}]")
    if not doc["changes"]:
        ok("No differences.")
    for r in doc["changes"]:
        text = f"{r['old']} → {r['new']}" if r["old"] and r["new"] else r["old"] or r["new"]
        print("  " + color("│  ", C.YELLOW) + color(r["change"].ljust(13), _COLORS.get(r["change"], C.YELLOW)) +
              color(r["subdomain"].ljust(42), C.WHITE) + color(text, C.DIM))
    for note in _notes(doc):
        warn(note)


def _changes_txt(doc: Dict) -> str:
    lines = [f"{TOOL_NAME} v{VERSION} — comparison of two harvests — {doc['domain']}", ""]
    lines += [f"{r['change']:<13}{r['subdomain']:<42} {r['old'] or '-'} -> {r['new'] or '-'}" for r in doc["changes"]]
    return "\n".join(lines + ([] if doc["changes"] else ["No differences."]) + _notes(doc)) + "\n"


def _changes_html(doc: Dict) -> str:
    rows  = doc["changes"]
    count = {k: sum(r["change"] == k for r in rows) for k in ("new", "gone")}
    body  = html_tiles([("New names", count["new"], ""), ("Gone names", count["gone"], ""),
                        ("Other changes", len(rows) - count["new"] - count["gone"], "address or HTTP status")])
    body += "".join(f"<p>{html.escape(n)}</p>" for n in _notes(doc))
    if rows:
        kinds = {"new": "medium", "gone": "info"}
        body += "<h2>Changes</h2>" + html_search("Filter…") + html_table(
            ["Change", "Subdomain", "Old", "New"],
            [[(html_chip(r["change"], kinds.get(r["change"], "low")), "n"), (html.escape(r["subdomain"]), "n"),
              r["old"], r["new"]] for r in rows], find=True)
    else:
        body += "<h2>No differences</h2>"
    return html_page(TOOL_NAME, VERSION, f"khaled.s.haddad · {SITE}", f"comparison — {doc['domain']}",
                     [("Generated", doc["generated"].replace("T", " "))], body)


CHANGE_FORMATS = {
    ".txt":  _changes_txt,
    ".json": lambda doc: json.dumps(doc, indent=2, ensure_ascii=False) + "\n",
    ".csv":  lambda doc: table_to_csv(["change", "subdomain", "old", "new"], doc["changes"]),
    ".html": _changes_html,
}


def save_changes(doc: Dict, path: str) -> bool:
    if save_text(path, CHANGE_FORMATS[Path(path).suffix.lower()](doc)):
        nfo(f"Saved → {path}")
        return True
    return False
