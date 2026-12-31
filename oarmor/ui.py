from .common import *  # noqa: F401,F403




# ═══════════════════════════════════════════════════════════════
#  OLog Design System
# ═══════════════════════════════════════════════════════════════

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




# Disable colors when output is not a TTY (e.g. piped/redirected).
if not sys.stdout.isatty() or os.environ.get("NO_COLOR"):
    for _name in list(vars(C)):
        if not _name.startswith("_") and _name.isupper():
            setattr(C, _name, "")




def color(text, clr):
    return clr + str(text) + C.RESET



def clear():
    os.system("cls" if os.name == "nt" else "clear")



def _raw_input(prompt=""):
    """input() wrapper that exits cleanly on EOF (non-interactive stream)."""
    try:
        return input(prompt)
    except EOFError:
        print()
        _warn("No interactive input stream (EOF) — exiting.")
        sys.exit(0)



def pause():
    _raw_input(color(
        "\n[↩] Press Enter to return to main menu...",
        C.YELLOW))



SEP  = color("─" * 62, C.CYAN)


SEP2 = color("═" * 62, C.CYAN)



def _ok(msg):   print(f"  {color('[✔]', C.GREEN)}  {msg}")


def _warn(msg): print(f"  {color('[!]', C.ORANGE)}  {msg}")


def _err(msg):  print(f"  {color('[✘]', C.RED)}  {msg}")


def _info(msg): print(f"  {color('[*]', C.CYAN)}  {msg}")


def _hit(label, value, col=C.WHITE):
    print(color(f"  {label:<22}", C.DIM) +
          color(str(value), col))




# ═══════════════════════════════════════════════════════════════
#  HEX DUMP (colored)
# ═══════════════════════════════════════════════════════════════

_SEC_COL = {
    "Ethernet Header": C.ORANGE,
    "ARP Packet":      C.CYAN,
    "Padding":         C.DIM,
}




# ═══════════════════════════════════════════════════════════════
#  BANNER
# ═══════════════════════════════════════════════════════════════

def show_banner():
    clear()
    print(color("""
  ██████╗  █████╗ ██████╗ ███╗   ███╗ ██████╗ ██████╗
 ██╔═══██╗██╔══██╗██╔══██╗████╗ ████║██╔═══██╗██╔══██╗
 ██║   ██║███████║██████╔╝██╔████╔██║██║   ██║██████╔╝
 ██║   ██║██╔══██║██╔══██╗██║╚██╔╝██║██║   ██║██╔══██╗
 ╚██████╔╝██║  ██║██║  ██║██║ ╚═╝ ██║╚██████╔╝██║  ██║
  ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝     ╚═╝ ╚═════╝ ╚═╝  ╚═╝""",
              C.CYAN))
    print(color("  OArmor", C.MAGENTA + C.BOLD) +
          color(f"  —  ARP Packet Crafter & Network Prober  {VERSION}",
                C.WHITE))
    print(color("  khaled.s.haddad", C.CYAN) +
          color("  ·  owlsec.org", C.CYAN))
    print(SEP)




# ═══════════════════════════════════════════════════════════════
#  HELP
# ═══════════════════════════════════════════════════════════════

def show_help():
    show_banner()
    print(color("""
  ╔══════════════════════════════════════════════════════════╗
  ║                   OArmor — HELP                           ║
  ╠══════════════════════════════════════════════════════════╣
  ║                                                          ║
  ║  ┌─ MODULES                                              ║
  ║  │  1  ARP Request     — who has <IP>?                   ║
  ║  │  2  ARP Reply       — <IP> is at <MAC>                ║
  ║  │  3  Gratuitous ARP  — announce IP ownership          ║
  ║  │  4  ARP Probe       — check IP conflict (RFC 5227)   ║
  ║  │  5  Decode Frame    — parse raw hex ARP frame        ║
  ║  │  6  ARP Sweep       — who-has scan over IP range     ║
  ║  │  7  Interfaces      — list NICs (name/mac/ip)        ║
  ║                                                          ║
  ║  ┌─ ARP FRAME TYPES                                      ║
  ║  │  Request     op=1  spa->tpa  tpa_mac=00:00:…          ║
  ║  │  Reply       op=2  spa->tpa  both MACs filled         ║
  ║  │  Gratuitous  op=1  spa==tpa broadcast                 ║
  ║  │  Probe       op=1  spa=0.0.0.0  RFC 5227              ║
  ║                                                          ║
  ║  ┌─ HEX DUMP COLORS                                      ║
  ║  │  Orange = Ethernet Header (14B)                       ║
  ║  │  Cyan   = ARP Packet (28B)                            ║
  ║  │  Dim    = Padding                                     ║
  ║                                                          ║
  ║  ┌─ TRANSMIT                                             ║
  ║  │  Requires root + AF_PACKET socket (Linux)             ║
  ║  │  sudo python3 OArmor.py                               ║
  ║                                                          ║
  ║  ┌─ OUTPUT  ->  oarmor_reports/                          ║
  ║  │  .bin  raw frame bytes                                ║
  ║  │  .hex  space-separated hex string                     ║
  ║  │  .txt  human-readable report                          ║
  ║                                                          ║
  ╚══════════════════════════════════════════════════════════╝
""", C.CYAN))
    pause()
