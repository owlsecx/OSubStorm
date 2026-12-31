

from .deps import sys, time
from .help import clear, err, pause, prompt, show_help
from .history import _session
from .modules import module_compare, module_deep_harvest, module_export, module_history, module_multi_domain, module_quick_harvest, module_single_source, module_source_select, module_whois
from .ui import C, banner, color

# ══════════════════════════════════════════════════════════════════════════════
#   MAIN MENU
# ══════════════════════════════════════════════════════════════════════════════

def main_menu():
    while True:
        clear()
        banner()

        # Session status bar
        if _session["domain"]:
            print("  " + color("Active session : ", C.DIM + C.WHITE) +
                  color(_session["domain"], C.CYAN + C.BOLD) +
                  color("   │   Subs : ", C.DIM + C.WHITE) +
                  color(str(len(_session["subs"])), C.LIME + C.BOLD) +
                  color("   │   At : ", C.DIM + C.WHITE) +
                  color(_session["timestamp"][:19], C.GRAY))
        else:
            print("  " + color("No active session", C.DIM))
        print()

        menu_items = [
            ("1", "Quick Harvest   ",  "Every source at once",         C.GREEN),
            ("2", "Deep Harvest    ",  "Sources + DNS resolve + HTTP probe",        C.LIME),
            ("3", "Source Select   ",  "Pick which sources to query",               C.CYAN),
            ("4", "Single Source   ",  "Query exactly one data source",             C.CYAN),
            ("5", "Multi-Domain    ",  "Batch-harvest a list of domains",           C.YELLOW),
            ("6", "Whois Lookup    ",  "Domain registration & RDAP info",           C.MAGENTA),
            ("7", "History         ",  "View this session's past harvests",         C.GRAY),
            ("8", "Export Results  ",  "Save last session — choose format & path",  C.ORANGE),
            ("9", "Compare         ",  "New and gone names of two harvests",        C.ORANGE),
        ]

        for num, name, desc, clr in menu_items:
            print("  " + color(f"[{num}]", clr) + "  " +
                  color(name, C.WHITE) +
                  color("— " + desc, C.DIM))

        print()
        print("  " + color("[H]", C.YELLOW) + "  " +
              color("Help            ", C.WHITE) +
              color("— Full guide, sources & export options", C.DIM))
        print("  " + color("[0]", C.RED) + "  " +
              color("Exit", C.WHITE))
        print()
        print(color("  " + "─" * 62, C.CYAN))

        try:
            choice = prompt("\nSelect option: ").upper()
        except EOFError:
            print(color("\n\n  [✔] Goodbye! — owlsec.org  🦉\n", C.LIME))
            sys.exit(0)

        dispatch = {
            "0": None,
            "H": lambda: (clear(), banner(), show_help(), pause()),
            "1": lambda: (module_quick_harvest(),  pause()),
            "2": lambda: (module_deep_harvest(),   pause()),
            "3": lambda: (module_source_select(),  pause()),
            "4": lambda: (module_single_source(),  pause()),
            "5": lambda: (module_multi_domain(),   pause()),
            "6": lambda: (module_whois(),          pause()),
            "7": lambda: (module_history(),        pause()),
            "8": lambda: (module_export(),         pause()),
            "9": lambda: (module_compare(),        pause()),
        }

        if choice == "0":
            print(color("\n  [✔] Goodbye! — owlsec.org  🦉\n", C.LIME))
            sys.exit(0)
        elif choice in dispatch and dispatch[choice]:
            try:
                dispatch[choice]()
            except EOFError:
                print(color("\n\n  [✔] Goodbye! — owlsec.org  🦉\n", C.LIME))
                sys.exit(0)
        else:
            err("Invalid option — type H for help")
            time.sleep(1)
