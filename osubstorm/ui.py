

from .deps import datetime, platform, sys

# ══════════════════════════════════════════════════════════════════════════════
#   TERMINAL COLORS & STYLING
# ══════════════════════════════════════════════════════════════════════════════

class C:
    RED     = "\033[91m"
    GREEN   = "\033[92m"
    YELLOW  = "\033[93m"
    CYAN    = "\033[96m"
    WHITE   = "\033[97m"
    BOLD    = "\033[1m"
    RESET   = "\033[0m"
    MAGENTA = "\033[95m"
    BLUE    = "\033[94m"
    DIM     = "\033[2m"
    ORANGE  = "\033[38;5;208m"
    UNDER   = "\033[4m"
    BLINK   = "\033[5m"
    BG_RED  = "\033[41m"
    BG_CYN  = "\033[46m"
    GRAY    = "\033[38;5;245m"
    PINK    = "\033[38;5;213m"
    LIME    = "\033[38;5;118m"

def color(text: str, clr: str) -> str:
    return clr + str(text) + C.RESET

def supports_color() -> bool:
    return hasattr(sys.stdout, "isatty") and sys.stdout.isatty()

# ══════════════════════════════════════════════════════════════════════════════
#   BANNER
# ══════════════════════════════════════════════════════════════════════════════

def banner():
    os_name = platform.system()
    now     = datetime.now().strftime("%Y-%m-%d  %H:%M:%S")
    print()
    print(color("  ╔══════════════════════════════════════════════════════════════╗", C.CYAN))
    print(color("  ║", C.CYAN) + color("""   ██████╗ ███████╗██╗   ██╗██████╗ ███████╗████████╗ ██████╗ ██████╗""",  C.BOLD + C.CYAN) + color("  ║", C.CYAN))
    print(color("  ║", C.CYAN) + color("""  ██╔═══██╗██╔════╝██║   ██║██╔══██╗██╔════╝╚══██╔══╝██╔═══██╗██╔══██╗ """, C.BOLD + C.CYAN) + color("║", C.CYAN))
    print(color("  ║", C.CYAN) + color("""  ██║   ██║███████╗██║   ██║██████╔╝███████╗   ██║   ██║   ██║██████╔╝ """, C.BOLD + C.CYAN) + color("║", C.CYAN))
    print(color("  ║", C.CYAN) + color("""  ██║   ██║╚════██║██║   ██║██╔══██╗╚════██║   ██║   ██║   ██║██╔══██╗ """, C.BOLD + C.CYAN) + color("║", C.CYAN))
    print(color("  ║", C.CYAN) + color("""  ╚██████╔╝███████║╚██████╔╝██████╔╝███████║   ██║   ╚██████╔╝██║  ██║ """, C.BOLD + C.CYAN) + color("║", C.CYAN))
    print(color("  ║", C.CYAN) + color("""   ╚═════╝ ╚══════╝ ╚═════╝ ╚═════╝ ╚══════╝   ╚═╝    ╚═════╝ ╚═╝  ╚═╝ """, C.BOLD + C.CYAN) + color("║", C.CYAN))
    print(color("  ╠══════════════════════════════════════════════════════════════╣", C.CYAN))
    print(color("  ║", C.CYAN) +
          color("    Subdomain & DNS Intelligence Harvester", C.BOLD + C.WHITE) +
          color("   v1.0     ", C.LIME) +
          color("║", C.CYAN))
    print(color("  ║", C.CYAN) +
          color("    100% Passive  ·  OSINT  ·  11 Sources  ·  Multi-Export   ", C.DIM + C.WHITE) +
          color("  ║", C.CYAN))
    print(color("  ╠══════════════════════════════════════════════════════════════╣", C.CYAN))
    print(color("  ║", C.CYAN) +
          color("  Developer : ", C.DIM + C.WHITE) +
          color("khaled.s.haddad", C.CYAN) +
          color("   |   Website : ", C.DIM + C.WHITE) +
          color("owlsec.org", C.CYAN) +
          color("             ║", C.CYAN))
    print(color("  ║", C.CYAN) +
          color("  Platform  : ", C.DIM + C.WHITE) +
          color(os_name.ljust(15), C.GRAY) +
          color("   |   Date    : ", C.DIM + C.WHITE) +
          color(now, C.GRAY) +
          color("   ║", C.CYAN))
    print(color("  ╚══════════════════════════════════════════════════════════════╝", C.CYAN))
    print()
