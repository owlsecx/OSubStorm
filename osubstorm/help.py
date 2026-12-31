

from .deps import os, platform
from .constants import VERSION
from .ui import C, color

# ══════════════════════════════════════════════════════════════════════════════
#   HELP PAGE  (enhanced)
# ══════════════════════════════════════════════════════════════════════════════

def show_help():
    W  = 70
    ln = "═" * W

    def box_top():
        print(color("  ╔" + ln + "╗", C.CYAN))

    def box_bot():
        print(color("  ╚" + ln + "╝", C.CYAN))

    def box_sep():
        print(color("  ╠" + ln + "╣", C.CYAN))

    def box_row(text: str, clr: str = C.WHITE, pad_left: int = 4):
        inner = " " * pad_left + text
        pad   = W - len(inner)
        print(color("  ║", C.CYAN) +
              color(inner, clr) +
              " " * max(pad, 0) +
              color("║", C.CYAN))

    def box_blank():
        print(color("  ║", C.CYAN) + " " * W + color("║", C.CYAN))

    def box_title(text: str):
        centered = text.center(W)
        print(color("  ║", C.CYAN) +
              color(centered, C.BOLD + C.YELLOW) +
              color("║", C.CYAN))

    def section_header(title: str):
        box_blank()
        inner = "  ┌─── " + title + " " + "─" * max(W - len(title) - 10, 2)
        pad   = W - len(inner)
        print(color("  ║", C.CYAN) +
              color(inner, C.BOLD + C.ORANGE) +
              " " * max(pad, 0) +
              color("║", C.CYAN))
        box_blank()

    def item(key: str, val: str, key_clr=C.CYAN, val_clr=C.WHITE):
        inner = f"    {key:<20}  {val}"
        print(color("  ║", C.CYAN) + color(f"    {key:<20}  ", key_clr) + color(val, val_clr) +
              " " * max(W - len(inner), 0) + color("║", C.CYAN))

    def note_line(text: str):
        inner = "    ◆  " + text
        pad   = W - len(inner)
        print(color("  ║", C.CYAN) +
              color("    ◆  ", C.YELLOW) +
              color(text, C.DIM + C.WHITE) +
              " " * max(pad, 0) +
              color("║", C.CYAN))

    print()
    box_top()
    box_blank()
    box_title(f"OSubStorm v{VERSION}  —  Help & Usage Guide")
    box_title("Subdomain & DNS Intelligence Harvester")
    box_blank()
    box_sep()

    # DESCRIPTION
    section_header("DESCRIPTION")
    for line in [
        "OSubStorm collects subdomains from up to 12 public sources:",
        "certificate logs, passive DNS databases, threat-intel feeds",
        "and web crawl archives. The harvest itself never contacts the",
        "target; Deep Harvest then looks the names up and opens them.",
    ]:
        box_row(line, C.WHITE)

    box_blank()
    box_sep()

    # MAIN MENU
    section_header("MAIN MENU OPTIONS")
    menu_items = [
        ("[1]  Quick Harvest",    "All sources — instant results table"),
        ("[2]  Deep Harvest",     "Sources + DNS resolve + HTTP probe"),
        ("[3]  Source Select",    "Choose specific sources to query"),
        ("[4]  Single Source",    "Query exactly one data source"),
        ("[5]  Multi-Domain",     "Batch-harvest a list of domains"),
        ("[6]  Whois Lookup",     "Fetch WHOIS info for a domain"),
        ("[7]  History",          "View past session summaries"),
        ("[8]  Export Results",   "Save session — choose format & path"),
        ("[9]  Compare",          "New and gone names of two saved harvests"),
        ("[H]  Help",             "This help page"),
        ("[0]  Exit",             "Quit OSubStorm"),
    ]
    for k, v in menu_items:
        item(k, v, C.CYAN, C.WHITE)

    box_blank()
    box_sep()

    # DATA SOURCES
    section_header("DATA SOURCES")
    sources = [
        ("crt.sh",          "Certificate Transparency logs"),
        ("CertSpotter",     "Certificate Transparency logs"),
        ("HackerTarget",    "Passive DNS (limited queries per day)"),
        ("RapidDNS",        "Passive DNS"),
        ("URLScan.io",      "Pages scanned by a browser"),
        ("Anubis",          "Collected subdomain database"),
        ("Archive.org",     "Addresses in the Wayback Machine"),
        ("CommonCrawl",     "Addresses of the newest web crawl"),
        ("AlienVault",      "Passive DNS        — key in $OTX_API_KEY"),
        ("Shodan",          "Internet scans     — key in $SHODAN_API_KEY"),
        ("VirusTotal",      "Passive DNS        — key in $VT_API_KEY"),
        ("SecurityTrails",  "DNS history — key in $SECURITYTRAILS_API_KEY"),
    ]
    for name, desc in sources:
        item(f"  {name}", desc, C.MAGENTA, C.DIM + C.WHITE)

    box_blank()
    box_sep()

    # EXPORT FORMATS
    section_header("EXPORT FORMATS")
    exports = [
        ("[TXT]",  "Plain numbered list — one subdomain per line"),
        ("[JSON]", "Structured data; needed for the comparison"),
        ("[CSV]",  "Spreadsheet-ready with all enrichment columns"),
        ("[HTML]", "One self-contained page with a filter"),
    ]
    for k, v in exports:
        item(k, v, C.GREEN, C.WHITE)

    box_blank()
    box_sep()

    # NOTES / LEGAL
    section_header("NOTES & LEGAL")
    for n in [
        "Sources never contact the target; the wildcard check asks DNS",
        "A source that fails is shown as failed, not as empty",
        "Automatic deduplication across all sources",
        "DNS resolution uses the resolver of this system",
        "HTTP probe: tries HTTPS first, then HTTP fallback",
        "Use ONLY on domains you own or have explicit permission",
        "OSubStorm is for authorized security research only",
    ]:
        note_line(n)

    box_blank()
    box_sep()

    # KEYBOARD SHORTCUTS
    section_header("TIPS")
    tips = [
        ("Terminal",    "OSubStorm example.com -o report.html   (see --help)"),
        ("Output path", "Can be absolute or relative — directories auto-created"),
        ("URL input",   "You can paste full URLs — protocol/path stripped auto"),
        ("CTRL+C",      "Safe interrupt — exits cleanly from any operation"),
    ]
    for k, v in tips:
        item(f"  {k}", v, C.YELLOW, C.WHITE)

    box_blank()
    box_bot()
    print()


# ══════════════════════════════════════════════════════════════════════════════
#   UI HELPERS
# ══════════════════════════════════════════════════════════════════════════════

def clear():
    os.system("cls" if platform.system() == "Windows" else "clear")

def pause():
    input(color("\n  [↩] Press Enter to return to main menu...", C.YELLOW))

def print_header(title: str, subtitle: str = ""):
    print()
    print(color("  ╔" + "═" * 62 + "╗", C.CYAN))
    inner = "  ║   " + title
    pad   = 64 - len(inner)
    print(color("  ║", C.CYAN) +
          color("   " + title, C.BOLD + C.CYAN) +
          " " * max(pad, 1) +
          color("║", C.CYAN))
    if subtitle:
        sinr = "     " + subtitle
        spad = 64 - len(sinr)
        print(color("  ║", C.CYAN) +
              color("     " + subtitle, C.DIM + C.WHITE) +
              " " * max(spad, 1) +
              color("║", C.CYAN))
    print(color("  ╚" + "═" * 62 + "╝", C.CYAN))
    print()

def section(title: str):
    print()
    print(color("  ┌─── ", C.YELLOW + C.BOLD) +
          color(title, C.BOLD + C.WHITE))

def row(key: str, val: str, width: int = 24, val_color: str = None):
    vc  = val_color or C.WHITE
    pad = width - len(str(key))
    print("  " + color("│  ", C.YELLOW) +
          color(str(key) + ":" + " " * max(pad, 1), C.CYAN) +
          color(str(val), vc))

def ok(msg: str):
    print("  " + color("[✔]", C.GREEN) + "  " + color(msg, C.WHITE))

def err(msg: str):
    print("  " + color("[✘]", C.RED) + "  " + color(msg, C.RED))

def warn(msg: str):
    print("  " + color("[!]", C.ORANGE) + "  " + color(msg, C.YELLOW))

def nfo(msg: str):
    print("  " + color("[*]", C.CYAN) + "  " + color(msg, C.DIM + C.WHITE))

def tip(msg: str):
    print("  " + color("[»]", C.MAGENTA) + "  " + color(msg, C.DIM + C.WHITE))

def src_line(source: str, new: int, total_from_src: int, total: int):
    new_clr = C.LIME if new > 0 else C.DIM
    src_pad = source.ljust(18)
    print("  " + color("│  ", C.YELLOW) +
          color(src_pad, C.WHITE) +
          color(f"+{new:<6}", new_clr) +
          color(f"src:{total_from_src:<7}", C.DIM) +
          color(f"total:{total}", C.CYAN))

def src_problem(source: str, reason: str):
    print("  " + color("│  ", C.YELLOW) + color(source.ljust(18), C.WHITE) + color(reason.ljust(44), C.ORANGE))

def prompt(msg: str) -> str:
    return input(color("  [»] ", C.YELLOW) + color(msg, C.WHITE)).strip()
