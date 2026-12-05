from .common import *  # noqa: F401,F403
from .net import list_interfaces, print_interfaces
from .ui import C, _info, _raw_input, _warn, color




# ═══════════════════════════════════════════════════════════════
#  INPUT HELPERS
# ═══════════════════════════════════════════════════════════════

def _ask(prompt, default=""):
    """Prompt user for input, returning default if blank."""
    suffix = (color(f" [{default}]", C.DIM) if default else "")
    raw = _raw_input(
        color(f"[»] {prompt}", C.CYAN)
        + suffix
        + color(": ", C.CYAN)).strip()
    return raw if raw else default



def _ask_int(prompt, default=1, min_val=1, max_val=9999) -> int:
    """Prompt for an integer with validation."""
    while True:
        raw = _ask(prompt, str(default))
        try:
            val = int(raw)
            if min_val <= val <= max_val:
                return val
            _warn(f"Enter a value between {min_val} and {max_val}.")
        except ValueError:
            _warn("Please enter a valid integer.")



def _ask_float(prompt, default=0.0, min_val=0.0) -> float:
    """Prompt for a float with validation."""
    while True:
        raw = _ask(prompt, str(default))
        try:
            val = float(raw)
            if val >= min_val:
                return val
            _warn(f"Enter a value >= {min_val}.")
        except ValueError:
            _warn("Please enter a valid number.")



def _ask_iface(prompt="Network interface", default="eth0") -> str:
    """Prompt for an interface, listing detected ones and validating choice."""
    ifaces = list_interfaces()
    names  = [n for _, n in ifaces]
    # Pick a sensible default (first non-loopback detected)
    if names:
        non_lo = [n for n in names if n != "lo"]
        default = (non_lo[0] if non_lo else names[0])
        print()
        _info("Detected interfaces:")
        print_interfaces()
        print()
    choice = _ask(prompt + " (name or index)", default)
    # Allow selection by numeric index
    if choice.isdigit():
        for idx, name in ifaces:
            if idx == int(choice):
                return name
    return choice



def _has_root() -> bool:
    """Return True if running as root (Linux/macOS) or admin (Windows)."""
    try:
        return os.geteuid() == 0
    except AttributeError:
        try:
            import ctypes
            return bool(ctypes.windll.shell32.IsUserAnAdmin())
        except Exception:
            return False
