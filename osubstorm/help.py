

from .deps import os, platform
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
        pad   = W - len(inner)
        print(color("  ║", C.CYAN) +
              color(f"    {key:<20}", key_clr) +
              color(val, val_clr) +
              " " * max(pad - len(f"    {key:<20}") + len(key) + 4, 0) +
              color("║", C.CYAN))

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
    box_title("OSubStorm v1.0  —  Help & Usage Guide")
    box_title("Subdomain & DNS Intelligence Harvester")
    box_blank()
    box_sep()

    # DESCRIPTION
    section_header("DESCRIPTION")
    for line in [
        "OSubStorm passively enumerates subdomains using 11 public",
        "intelligence APIs: certificate logs, passive DNS databases,",
        "threat-intel feeds, and web crawl archives.",
        "Zero packets are sent to the target itself.",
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
        ("[H]  Help",             "This help page"),
        ("[0]  Exit",             "Quit OSubStorm"),
    ]
    for k, v in menu_items:
        item(k, v, C.CYAN, C.WHITE)

    box_blank()
    box_sep()

    # DATA SOURCES
    section_header("DATA SOURCES  (11 passive engines)")
    sources = [
        ("crt.sh",          "Certificate Transparency logs — real-time SSL/TLS"),
        ("HackerTarget",    "Passive DNS database — fast, broad coverage"),
        ("BufferOver",      "FDNS/RDNS mass-DNS dataset"),
        ("AlienVault OTX",  "Threat-intel passive DNS with pagination"),
        ("RapidDNS",        "Community mass-DNS scanning dataset"),
        ("URLScan.io",      "Browser-based crawl & domain index"),
        ("Archive.org",     "Wayback Machine CDX API — historical URLs"),
        ("ThreatCrowd",     "Community threat-intelligence graph"),
        ("Shodan (passive)","Internet-wide scan data (no API key needed)"),
        ("VirusTotal",      "Domain report passive subdomains (public API)"),
        ("SecurityTrails",  "DNS history & passive subdomain data"),
    ]
    for name, desc in sources:
        item(f"  {name}", desc, C.MAGENTA, C.DIM + C.WHITE)

    box_blank()
    box_sep()

    # EXPORT FORMATS
    section_header("EXPORT FORMATS")
    exports = [
        ("[TXT]",  "Plain numbered list — one subdomain per line"),
        ("[JSON]", "Structured data with IP, HTTP status, metadata"),
        ("[CSV]",  "Spreadsheet-ready with all enrichment columns"),
        ("[HTML]", "Interactive browser report with filtering"),
    ]
    for k, v in exports:
        item(k, v, C.GREEN, C.WHITE)

    box_blank()
    box_sep()

    # NOTES / LEGAL
    section_header("NOTES & LEGAL")
    for n in [
        "100% passive — no packets ever sent to target systems",
        "Rate-limited between each source to avoid bans",
        "Automatic deduplication across all sources",
        "DNS resolution uses system resolver (non-recursive)",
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
        ("Auto-save",   "Enable in session settings to save after every harvest"),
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

def prompt(msg: str) -> str:
    return input(color("  [»] ", C.YELLOW) + color(msg, C.WHITE)).strip()
