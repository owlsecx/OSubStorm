from .deps import REQUESTS_OK, atexit, os, signal, sys, threading
from .cli import run_cli
from .menu import main_menu
from .ui import C, color


# ══════════════════════════════════════════════════════════════════════════════
#   ENTRY POINT
# ══════════════════════════════════════════════════════════════════════════════


def single_interrupt() -> None:
    """Make one Ctrl+C count once.

    A packaged program receives it twice, and the second one would break off
    the clean-up that the first one started."""
    armed = True

    def rearm():
        nonlocal armed
        armed = True

    def handler(signum, frame):
        nonlocal armed
        if not armed:           # the second one arrives while the first is raised
            return
        armed = False
        timer = threading.Timer(0.7, rearm)
        timer.daemon = True
        timer.start()
        raise KeyboardInterrupt

    signal.signal(signal.SIGINT, handler)
    atexit.register(signal.signal, signal.SIGINT, signal.SIG_IGN)


def main_guard():
    single_interrupt()
    if not REQUESTS_OK:
        print(color("  [✘] Missing dependency: pip install requests", C.RED))
        sys.exit(1)
    try:
        if len(sys.argv) > 1:
            sys.exit(run_cli(sys.argv[1:]))
        main_menu()
    except KeyboardInterrupt:
        print(color("\n\n  [✔] Stopped — owlsec.org 🦉\n", C.YELLOW))
        # do not wait for lookups that are still on their way
        sys.stdout.flush()
        os._exit(130)
