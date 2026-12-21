from .deps import REQUESTS_OK, signal, sys
from .constants import VERSION
from .menu import main_menu
from .session import action_self_test
from .ui import C, color

# ══════════════════════════════════════════════════════════════════════════════
#   ENTRY POINT
# ══════════════════════════════════════════════════════════════════════════════

def _handle_sigint(sig, frame):
    print(color("\n\n  [✔] Interrupted — owlsec.org 🦉\n", C.YELLOW))
    sys.exit(0)

def main_guard():
    import argparse
    ap = argparse.ArgumentParser(prog="OSubStorm",
                                 description="Passive Subdomain Harvester — owlsec.org")
    ap.add_argument("--self-test", action="store_true",
                    help="Offline sandboxed self-test (no network)")
    ap.add_argument("--version", action="version",
                    version=f"OSubStorm {VERSION} — owlsec.org")
    args, _unknown = ap.parse_known_args()
    if args.self_test:
        raise SystemExit(action_self_test())

    if not REQUESTS_OK:
        print("\033[91m  [✘] Missing dependency: pip install requests\033[0m")
        sys.exit(1)

    signal.signal(signal.SIGINT, _handle_sigint)

    try:
        main_menu()
    except KeyboardInterrupt:
        print(color("\n\n  [✔] Stopped — owlsec.org 🦉\n", C.YELLOW))
    except Exception as e:
        print(color(f"\n  [✘] Fatal error: {e}\n", C.RED))
        sys.exit(1)
