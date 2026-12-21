

from .deps import threading, time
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
    while not done.is_set():
        print(color(f"  [{SPIN_CHARS[i % len(SPIN_CHARS)]}] ", C.CYAN) +
              color(msg, C.DIM + C.WHITE), end="\r", flush=True)
        time.sleep(0.1)
        i += 1
    print(" " * (len(msg) + 12), end="\r")
    if exception[0]:
        raise exception[0]
    return result[0]

def progress_bar(current: int, total: int, width: int = 30, label: str = "") -> str:
    if total == 0:
        pct = 0
    else:
        pct = min(current / total, 1.0)
    filled = int(pct * width)
    bar    = "█" * filled + "░" * (width - filled)
    return (color(f"  [{bar}]", C.CYAN) +
            color(f" {current}/{total}", C.WHITE) +
            (color(f"  {label}", C.DIM) if label else ""))
