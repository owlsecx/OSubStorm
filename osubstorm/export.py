from .deps import Any, Dict, List, Optional, Path, csv, datetime, html, io, json
from .constants import SITE, TOOL_NAME, VERSION
from .help import err, ok, prompt, section
from .htmlkit import html_chip, html_page, html_search, html_table, html_tiles
from .output_path import ask_output_path
from .ui import C, color


# ══════════════════════════════════════════════════════════════════════════════
#   EXPORT ENGINE  (every format is made of the document that JSON holds)
# ══════════════════════════════════════════════════════════════════════════════


def make_document(domain: str, subs: List[str],
                  dns_map: Optional[Dict] = None,
                  http_map: Optional[Dict] = None,
                  hints: Optional[Dict[str, str]] = None,
                  sources: Optional[Dict[str, Any]] = None,
                  found_by: Optional[Dict[str, List[str]]] = None) -> Dict[str, Any]:
    data: Dict[str, Any] = {
        "tool":       TOOL_NAME,
        "version":    VERSION,
        "developer":  "khaled.s.haddad",
        "website":    SITE,
        "generated":  datetime.now().isoformat(timespec="seconds"),
        "domain":     domain,
        "total":      len(subs),
        "sources":    sources or {},
        "subdomains": [],
    }
    for s in subs:
        entry: Dict[str, Any] = {"subdomain": s}
        if found_by:
            entry["sources"] = sorted(found_by.get(s, []))
        if dns_map and s in dns_map:
            entry["ip"] = dns_map[s]
        if http_map and s in http_map:
            entry["http_status"], entry["http_url"] = http_map[s] or (None, None)
        if hints and s in hints:
            entry["takeover_hint"] = hints[s]
        data["subdomains"].append(entry)
    return data


def _problems(doc: Dict) -> List[str]:
    return [f"{name}: {v}" for name, v in doc["sources"].items() if isinstance(v, str)]


def to_txt(doc: Dict) -> str:
    lines = [f"{TOOL_NAME} v{VERSION} — {SITE}", f"Target  : {doc['domain']}", f"Total   : {doc['total']}",
             f"Date    : {doc['generated']}"]
    lines += [f"Source  : {p}" for p in _problems(doc)]
    lines.append("=" * 60)
    for i, e in enumerate(doc["subdomains"], 1):
        extra = [str(e[k]) for k in ("ip", "http_status") if e.get(k)]
        if e.get("takeover_hint"):
            extra.append("CNAME " + e["takeover_hint"])
        lines.append(f"{i:6}. {e['subdomain']}" + (f"   {'  '.join(extra)}" if extra else ""))
    return "\n".join(lines) + "\n"


def to_json(doc: Dict) -> str:
    return json.dumps(doc, indent=2, ensure_ascii=False) + "\n"


def table_to_csv(fields: List[str], rows: List[Dict]) -> str:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=fields, extrasaction="ignore")
    writer.writeheader()
    # a spreadsheet must not run a text as a formula
    writer.writerows({k: "'" + v if isinstance(v, str) and v[:1] in ("=", "+", "-", "@") else v
                      for k, v in r.items()} for r in rows)
    return buf.getvalue()


def to_csv(doc: Dict) -> str:
    fields = ["#", "subdomain"] + [k for k in ("ip", "http_status", "http_url", "takeover_hint", "sources")
                                   if any(k in e for e in doc["subdomains"])]
    return table_to_csv(fields, [{"#": i, **e, "sources": " ".join(e.get("sources", []))}
                                 for i, e in enumerate(doc["subdomains"], 1)])


def to_html(doc: Dict) -> str:
    subs = doc["subdomains"]
    live = sum(bool(e.get("ip")) for e in subs)
    http = sum(bool(e.get("http_status")) for e in subs)
    hints = [e for e in subs if e.get("takeover_hint")]
    body = html_tiles([("Subdomains", doc["total"], doc["domain"]),
                       ("With an address", live if any("ip" in e for e in subs) else "–", "DNS"),
                       ("Web servers", http if any("http_status" in e for e in subs) else "–", "HTTP answers"),
                       ("Takeover hints", len(hints), "dead CNAME records")])
    rows = []
    for e in subs:
        status = e.get("http_status")
        kind = "good" if status and status < 400 else "medium"
        rows.append([(html.escape(e["subdomain"]), "n"), e.get("ip") or "",
                     (html_chip(status, kind) if status else "", "n"), e.get("http_url") or "",
                     (html_chip("CNAME " + e["takeover_hint"], "high") if e.get("takeover_hint") else "", ""),
                     ", ".join(e.get("sources", []))])
    body += "<h2>Subdomains</h2>" + html_search("Filter…") + html_table(
        ["Subdomain", "Address", "HTTP", "Final URL", "Note", "Found by"], rows, find=True)
    if doc["sources"]:
        body += "<h2>Sources</h2>" + html_table(["Source", "Result"], [
            [n, f"{v} names" if isinstance(v, int) else v] for n, v in doc["sources"].items()])
    return html_page(TOOL_NAME, VERSION, f"khaled.s.haddad · {SITE}", doc["domain"],
                     [("Generated", doc["generated"].replace("T", " "))], body)


FORMATS = {".txt": to_txt, ".json": to_json, ".csv": to_csv, ".html": to_html}


def save_text(path: str, text: str) -> bool:
    target = Path(path).expanduser()
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        with open(target, "w", newline="", encoding="utf-8") as f:
            f.write(text)
        return True
    except OSError as e:
        err(f"Export failed: {e}")
        return False


# ══════════════════════════════════════════════════════════════════════════════
#   EXPORT DISPATCHER  (format + path chooser)
# ══════════════════════════════════════════════════════════════════════════════


def run_export(doc: Dict, name: str, formats=None):
    section("Export Format")
    kinds = [("1", ".txt",  "Plain numbered list"), ("2", ".json", "Structured, for a later comparison"),
             ("3", ".csv",  "Spreadsheet-ready"), ("4", ".html", "One page for the browser")]
    for num, ext, desc in kinds:
        print("  " + color(f"[{num}]", C.CYAN) +
              color(f"  {ext[1:].upper().ljust(6)}", C.WHITE) +
              color(f"  {ext.ljust(8)}", C.LIME) +
              color(f"— {desc}", C.DIM))
    ch  = prompt("Select format [1-4]: ")
    ext = next((k[1] for k in kinds if k[0] == ch), None)
    if not ext:
        err("Invalid format choice"); return
    path = ask_output_path(name, ext)
    if save_text(path, (formats or FORMATS)[ext](doc)):
        print()
        ok(f"Saved as {ext[1:].upper()}  →  {path}")
