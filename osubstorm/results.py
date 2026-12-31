

from .deps import Dict, List, Optional, Set
from .help import nfo, row, section, warn
from .ui import C, color

# ══════════════════════════════════════════════════════════════════════════════
#   RESULT DISPLAY
# ══════════════════════════════════════════════════════════════════════════════

def display_results(subs: List[str],
                    dns_map: Optional[Dict] = None,
                    http_map: Optional[Dict] = None,
                    max_display: int = 300):
    if not subs:
        warn("No subdomains found")
        return

    section(f"Results  [{len(subs)} subdomains found]")
    has_dns  = bool(dns_map)
    has_http = bool(http_map)

    header = ("  " + color("│  ", C.YELLOW) +
               color("#".ljust(6),    C.DIM + C.BOLD) +
               color("Subdomain".ljust(42), C.DIM + C.BOLD) +
               (color("IP Address".ljust(18),  C.DIM + C.BOLD) if has_dns  else "") +
               (color("HTTP".ljust(8), C.DIM + C.BOLD)         if has_http else "") +
               (color("Status", C.DIM + C.BOLD)                if has_http else ""))
    print(header)
    print("  " + color("│  ", C.YELLOW) +
          color("─" * (50 + (18 if has_dns else 0) + (16 if has_http else 0)), C.DIM))

    shown = subs[:max_display]
    for i, sub in enumerate(shown, 1):
        ip   = dns_map.get(sub)  if has_dns  else None
        http = http_map.get(sub) if has_http else None

        ip_str = color(str(ip)[:25].ljust(18), C.CYAN) if ip else color("—".ljust(18), C.DIM)

        http_str = ""
        alive_mark = color(" ○", C.DIM)
        if has_http:
            if http:
                sc = http[0]
                hclr = C.LIME if sc < 300 else (C.YELLOW if sc < 400 else C.RED)
                http_str   = color(f"{sc}".ljust(8), hclr)
                alive_mark = color(" ●", C.LIME)
            else:
                http_str = color("—".ljust(8), C.DIM)
        elif ip:
            alive_mark = color(" ●", C.GREEN)

        row_line = ("  " + color("│  ", C.YELLOW) +
                    color(f"{i:<6}", C.DIM) +
                    color(sub.ljust(42), C.WHITE) +
                    (ip_str   if has_dns  else "") +
                    (http_str if has_http else "") +
                    alive_mark)
        print(row_line)

    if len(subs) > max_display:
        print()
        nfo(f"Showing first {max_display} of {len(subs)} — use Export to see all")


def print_summary(domain: str, subs: Set[str],
                  elapsed: float,
                  dns_map: Optional[Dict] = None,
                  http_map: Optional[Dict] = None,
                  wildcard_ip: Optional[str] = None,
                  failed: Optional[List[str]] = None,
                  hints: Optional[Dict[str, str]] = None,
                  checked: bool = True):
    section("Session Summary")
    row("Domain",     domain)
    row("Total subs", str(len(subs)),
        val_color=C.LIME if subs else C.DIM)
    row("Elapsed",    f"{elapsed:.1f}s")

    if failed:
        row("Incomplete", f"no answer from {', '.join(failed)}", val_color=C.ORANGE)
    if wildcard_ip:
        row("Wildcard DNS", f"DETECTED ({wildcard_ip})",
            val_color=C.ORANGE)
    elif checked:
        row("Wildcard DNS", "Not detected", val_color=C.GREEN)

    if dns_map:
        alive = sum(1 for v in dns_map.values() if v)
        row("DNS alive", str(alive),
            val_color=C.LIME if alive else C.DIM)

    if http_map:
        http_alive = sum(1 for v in http_map.values() if v)
        row("HTTP alive", str(http_alive),
            val_color=C.LIME if http_alive else C.DIM)
        s2xx = sum(1 for v in http_map.values() if v and v[0] < 300)
        s3xx = sum(1 for v in http_map.values() if v and 300 <= v[0] < 400)
        s4xx = sum(1 for v in http_map.values() if v and 400 <= v[0] < 500)
        s5xx = sum(1 for v in http_map.values() if v and v[0] >= 500)
        if s2xx: row("  2xx OK",      str(s2xx), val_color=C.LIME)
        if s3xx: row("  3xx Redirect",str(s3xx), val_color=C.YELLOW)
        if s4xx: row("  4xx Client",  str(s4xx), val_color=C.DIM)
        if s5xx: row("  5xx Server",  str(s5xx), val_color=C.RED)
    if wildcard_ip and dns_map:
        same = sum(1 for v in dns_map.values() if v == wildcard_ip)
        row("  wildcard only", f"{same} names have just the wildcard address", val_color=C.ORANGE)
    if hints:
        section("Takeover Hints — CNAME records that lead nowhere")
        for sub, text in sorted(hints.items()):
            warn(f"{sub} → {text}")

