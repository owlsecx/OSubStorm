

from .deps import datetime, os
from .help import prompt, section, tip
from .ui import C, color

# ══════════════════════════════════════════════════════════════════════════════
#   OUTPUT PATH SELECTOR
# ══════════════════════════════════════════════════════════════════════════════

def ask_output_path(domain: str, ext: str) -> str:
    """Interactive output-path picker with smart suggestions."""
    ts      = datetime.now().strftime("%Y%m%d_%H%M%S")
    default = f"osubstorm_{domain}_{ts}{ext}"

    print()
    section("Output Location")
    tip("Where do you want to save the results?")
    print()
    suggestions = [
        ("1", f"./{default}",                    "Current directory"),
        ("2", f"~/Desktop/{default}",            "Desktop"),
        ("3", f"~/Documents/recon/{default}",    "Documents/recon"),
        ("4", f"/tmp/{default}",                 "/tmp (temporary)"),
        ("5", "Custom path",                     "Type your own path"),
    ]
    for num, path, label in suggestions:
        print("  " + color(f"[{num}]", C.CYAN) + "  " +
              color(path[:46].ljust(48), C.WHITE) +
              color(f"← {label}", C.DIM))

    ch = prompt("Choose [1-5] or paste a path: ")

    mapping = {
        "1": f"./{default}",
        "2": os.path.expanduser(f"~/Desktop/{default}"),
        "3": os.path.expanduser(f"~/Documents/recon/{default}"),
        "4": f"/tmp/{default}",
    }

    if ch in mapping:
        chosen = mapping[ch]
    elif ch == "5" or (ch and ch not in mapping):
        typed = ch if ch not in ("5",) else prompt("Enter full path: ")
        if not typed:
            typed = default
        # Expand home dir
        typed = os.path.expanduser(typed)
        # Append extension if missing
        if not typed.endswith(ext):
            typed += ext
        chosen = typed
    else:
        chosen = default

    # Auto-create directories
    d = os.path.dirname(os.path.abspath(chosen))
    try:
        os.makedirs(d, exist_ok=True)
    except Exception:
        pass

    return chosen
