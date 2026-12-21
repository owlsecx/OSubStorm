

from .deps import Dict, List, Optional, csv, datetime, json, os, tempfile
from .help import err, ok, prompt, row, section, warn
from .output_path import ask_output_path
from .ui import C, color

# ══════════════════════════════════════════════════════════════════════════════
#   EXPORT ENGINE
# ══════════════════════════════════════════════════════════════════════════════

def export_txt(domain: str, subs: List[str], path: str) -> bool:
    try:
        d = os.path.dirname(os.path.abspath(path)) or "."
        os.makedirs(d, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"OSubStorm v1.0 — owlsec.org\n")
            f.write(f"Target  : {domain}\n")
            f.write(f"Total   : {len(subs)}\n")
            f.write(f"Date    : {datetime.now().isoformat()}\n")
            f.write("=" * 60 + "\n")
            for i, s in enumerate(subs, 1):
                f.write(f"{i:6}. {s}\n")
        return True
    except Exception as e:
        err(f"TXT export failed: {e}")
        return False


def export_json(domain: str, subs: List[str], path: str,
                dns_map: Optional[Dict] = None,
                http_map: Optional[Dict] = None) -> bool:
    try:
        data = {
            "tool":       "OSubStorm",
            "version":    "1.0",
            "developer":  "khaled.s.haddad",
            "website":    "owlsec.org",
            "generated":  datetime.now().isoformat(),
            "domain":     domain,
            "total":      len(subs),
            "subdomains": [],
        }
        for s in subs:
            entry: Dict = {"subdomain": s}
            if dns_map:
                entry["ip"] = dns_map.get(s)
            if http_map:
                h = http_map.get(s)
                entry["http_status"] = h[0] if h else None
                entry["http_url"]    = h[1] if h else None
            data["subdomains"].append(entry)

        d   = os.path.dirname(os.path.abspath(path)) or "."
        os.makedirs(d, exist_ok=True)
        fd, tmp = tempfile.mkstemp(prefix=".tmp_", suffix=".json", dir=d)
        with os.fdopen(fd, "w") as f:
            json.dump(data, f, indent=2)
        os.replace(tmp, path)
        return True
    except Exception as e:
        err(f"JSON export failed: {e}")
        return False


def export_csv(domain: str, subs: List[str], path: str,
               dns_map: Optional[Dict] = None,
               http_map: Optional[Dict] = None) -> bool:
    try:
        d = os.path.dirname(os.path.abspath(path)) or "."
        os.makedirs(d, exist_ok=True)
        with open(path, "w", newline="", encoding="utf-8") as f:
            fields = ["#", "subdomain"]
            if dns_map:
                fields.append("ip")
            if http_map:
                fields += ["http_status", "http_url"]
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            for i, s in enumerate(subs, 1):
                row_data: Dict = {"#": i, "subdomain": s}
                if dns_map:
                    row_data["ip"] = dns_map.get(s) or ""
                if http_map:
                    h = http_map.get(s)
                    row_data["http_status"] = h[0] if h else ""
                    row_data["http_url"]    = h[1] if h else ""
                writer.writerow(row_data)
        return True
    except Exception as e:
        err(f"CSV export failed: {e}")
        return False


def export_html(domain: str, subs: List[str], path: str,
                dns_map: Optional[Dict] = None,
                http_map: Optional[Dict] = None) -> bool:
    try:
        d = os.path.dirname(os.path.abspath(path)) or "."
        os.makedirs(d, exist_ok=True)

        rows_html = ""
        for i, s in enumerate(subs, 1):
            ip   = (dns_map.get(s)  or "") if dns_map  else ""
            http = (http_map.get(s)      ) if http_map else None
            sc   = http[0] if http else ""
            url  = http[1] if http else ""
            sc_class = ""
            if sc:
                sc_class = ("ok" if sc < 300 else
                            "redir" if sc < 400 else
                            "err")
            rows_html += f"""
      <tr>
        <td>{i}</td>
        <td class="sub">{s}</td>
        <td>{ip}</td>
        <td class="{sc_class}">{sc}</td>
        <td class="url"><a href="{url}" target="_blank">{url[:60]}</a></td>
      </tr>"""

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>OSubStorm — {domain}</title>
<style>
  *{{box-sizing:border-box;margin:0;padding:0}}
  body{{background:#0d1117;color:#e6edf3;font-family:monospace;padding:20px}}
  h1{{color:#58a6ff;margin-bottom:4px}}
  .meta{{color:#8b949e;margin-bottom:20px;font-size:13px}}
  .toolbar{{margin-bottom:12px;display:flex;gap:10px;align-items:center}}
  input#filter{{background:#161b22;border:1px solid #30363d;color:#e6edf3;
                padding:6px 12px;border-radius:6px;font-size:13px;width:320px}}
  .badge{{background:#21262d;border:1px solid #30363d;border-radius:20px;
          padding:3px 12px;font-size:12px;color:#8b949e}}
  table{{width:100%;border-collapse:collapse;font-size:13px}}
  th{{background:#161b22;color:#8b949e;padding:8px 12px;text-align:left;
      border-bottom:1px solid #21262d;position:sticky;top:0}}
  td{{padding:7px 12px;border-bottom:1px solid #161b22}}
  tr:hover td{{background:#161b22}}
  .sub{{color:#79c0ff;font-weight:bold}}
  .ok{{color:#3fb950}}.redir{{color:#d29922}}.err{{color:#f85149}}
  .url a{{color:#8b949e;text-decoration:none}}
  .url a:hover{{color:#58a6ff}}
  .footer{{margin-top:20px;color:#484f58;font-size:11px;text-align:center}}
</style>
</head>
<body>
<h1>🦉 OSubStorm v1.0</h1>
<div class="meta">
  Target: <strong style="color:#e6edf3">{domain}</strong> &nbsp;|&nbsp;
  Total: <strong style="color:#3fb950">{len(subs)}</strong> subdomains &nbsp;|&nbsp;
  Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")} &nbsp;|&nbsp;
  owlsec.org
</div>
<div class="toolbar">
  <input id="filter" type="text" placeholder="🔍 Filter subdomains..." oninput="filterTable()">
  <span class="badge" id="count">{len(subs)} results</span>
</div>
<table id="tbl">
  <thead>
    <tr>
      <th>#</th><th>Subdomain</th><th>IP Address</th>
      <th>HTTP</th><th>URL</th>
    </tr>
  </thead>
  <tbody>{rows_html}
  </tbody>
</table>
<div class="footer">OSubStorm v1.0 — owlsec.org — khaled.s.haddad — {datetime.now().year}</div>
<script>
function filterTable(){{
  var f=document.getElementById('filter').value.toLowerCase();
  var rows=document.querySelectorAll('#tbl tbody tr');
  var shown=0;
  rows.forEach(function(r){{
    var t=r.innerText.toLowerCase();
    if(t.includes(f)){{r.style.display='';shown++;}}
    else{{r.style.display='none';}}
  }});
  document.getElementById('count').textContent=shown+' results';
}}
</script>
</body>
</html>"""
        with open(path, "w", encoding="utf-8") as f:
            f.write(html)
        return True
    except Exception as e:
        err(f"HTML export failed: {e}")
        return False


# ══════════════════════════════════════════════════════════════════════════════
#   EXPORT DISPATCHER  (format + path chooser)
# ══════════════════════════════════════════════════════════════════════════════

def run_export(domain: str, subs: List[str],
               dns_map: Optional[Dict] = None,
               http_map: Optional[Dict] = None):
    if not subs:
        warn("Nothing to export — run a harvest first")
        return

    section("Export Format")
    formats = [
        ("1", "TXT",  ".txt",  "Plain numbered list"),
        ("2", "JSON", ".json", "Structured with DNS/HTTP metadata"),
        ("3", "CSV",  ".csv",  "Spreadsheet-ready"),
        ("4", "HTML", ".html", "Interactive browser report"),
    ]
    for num, name, ext, desc in formats:
        print("  " + color(f"[{num}]", C.CYAN) +
              color(f"  {name.ljust(6)}", C.WHITE) +
              color(f"  {ext.ljust(8)}", C.LIME) +
              color(f"— {desc}", C.DIM))

    ch = prompt("Select format [1-4]: ")
    fmt_map = {f[0]: f for f in formats}
    if ch not in fmt_map:
        err("Invalid format choice"); return

    _, fmt_name, ext, _ = fmt_map[ch]
    path = ask_output_path(domain, ext)

    dispatch = {
        "1": lambda: export_txt(domain, subs, path),
        "2": lambda: export_json(domain, subs, path, dns_map, http_map),
        "3": lambda: export_csv(domain, subs, path, dns_map, http_map),
        "4": lambda: export_html(domain, subs, path, dns_map, http_map),
    }

    if dispatch[ch]():
        print()
        ok(f"Saved as {fmt_name}  →  {path}")
        row("Subdomains", str(len(subs)))
        row("Format",     fmt_name)
        row("Path",       path)
    else:
        err("Export failed")
