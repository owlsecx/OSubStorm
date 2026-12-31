

from .deps import sys, threading
from .ui import C, color

# ══════════════════════════════════════════════════════════════════════════════
#   SPINNER / PROGRESS
# ══════════════════════════════════════════════════════════════════════════════

SPIN_CHARS = ["⠋","⠙","⠹","⠸","⠼","⠴","⠦","⠧","⠇","⠏"]

def spinner_run(msg: str, fn, *args):
    result    = [None]
    exception = [None]
    done      = threading.Event()

    def _worker():
        try:
            result[0] = fn(*args)
        except Exception as e:
            exception[0] = e
        finally:
            done.set()

    t = threading.Thread(target=_worker, daemon=True)
    t.start()
    i = 0
    while not done.wait(0.1):
        if not sys.stdout.isatty():
            continue
        print(color(f"  [{SPIN_CHARS[i % len(SPIN_CHARS)]}] ", C.CYAN) +
              color(msg, C.DIM + C.WHITE), end="\r", flush=True)
        i += 1
    if i:
        print(" " * (len(msg) + 12), end="\r")
    if exception[0]:
        raise exception[0]
    return result[0]
