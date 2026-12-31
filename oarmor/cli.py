from .interrupt import single_interrupt
from .common import SITE
from .common import DEV
from .common import *  # noqa: F401,F403
from .actions import action_decode, action_gratuitous, action_interfaces, action_probe, action_reply, action_request, action_sweep
from .net import print_interfaces
from .prompt import _has_root
from .ui import C, SEP, _raw_input, _warn, clear, color, show_banner, show_help




# ═══════════════════════════════════════════════════════════════
#  MAIN MENU
# ═══════════════════════════════════════════════════════════════

def main_menu():
    while True:
        show_banner()

        root_s = (
            color("✔ root  — transmit enabled", C.GREEN)
            if _has_root()
            else color("✘ not root — craft only", C.DIM))
        print(f"  {root_s}")
        print()

        items = [
            ("1", "ARP Request",
             "who has <IP>? — standard lookup"),
            ("2", "ARP Reply",
             "<IP> is at <MAC> — spoofable"),
            ("3", "Gratuitous ARP",
             "announce IP ownership (broadcast)"),
            ("4", "ARP Probe",
             "IP conflict check  RFC 5227"),
            ("5", "Decode Frame",
             "parse raw hex → field breakdown"),
            ("6", "ARP Sweep",
             "who-has scan over IP range / CIDR"),
            ("7", "Interfaces",
             "list NICs with mac / ip"),
        ]
        for key, name, desc in items:
            k_c = color(f"[{key}]", C.CYAN)
            n_c = color(name, C.WHITE)
            d_c = color(f"─ {desc}", C.DIM)
            print(f"  {k_c}  {n_c:<22} {d_c}")

        print()
        k_h = color("[H]", C.YELLOW)
        k_x = color("[X]", C.RED)
        print(f"  {k_h}  {color('Help', C.YELLOW)}"
              f"                        "
              f"{k_x}  {color('Exit', C.RED)}")
        print()
        print(SEP)

        choice = _raw_input(
            color("[»] Select: ", C.CYAN)
        ).strip().upper()

        try:
            if   choice == "1": action_request()
            elif choice == "2": action_reply()
            elif choice == "3": action_gratuitous()
            elif choice == "4": action_probe()
            elif choice == "5": action_decode()
            elif choice == "6": action_sweep()
            elif choice == "7": action_interfaces()
            elif choice == "H": show_help()
            elif choice in ("X", "Q", "0"):
                clear()
                print(color(
                    f"\n  [✔] OArmor closed.  "
                    f"{DEV}  ·  {SITE}\n",
                    C.CYAN))
                sys.exit(0)
            else:
                _warn("Invalid choice.")
                time.sleep(0.6)
        except KeyboardInterrupt:
            # Return to the menu rather than exiting the program.
            print()
            _warn("Action cancelled — returning to menu.")
            time.sleep(0.6)




# ═══════════════════════════════════════════════════════════════
#  ENTRY POINT
# ═══════════════════════════════════════════════════════════════

def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        prog=TOOL,
        description=f"{TOOL} {VERSION} — ARP Packet Crafter & Network Prober",
        add_help=True)
    parser.add_argument(
        "-v", "--version", action="version",
        version=f"{TOOL} {VERSION}  ·  {DEV}  ·  {SITE}")
    parser.add_argument(
        "-i", "--interfaces", action="store_true",
        help="list detected network interfaces and exit")
    return parser.parse_args(argv)




def main():
    single_interrupt()
    args = parse_args()
    if args.interfaces:
        print(f"{TOOL} {VERSION} — interfaces:")
        print_interfaces()
        return
    try:
        main_menu()
    except KeyboardInterrupt:
        clear()
        print(color(f"\n  [!] OArmor interrupted.  {DEV}  ·  {SITE}\n", C.YELLOW))
        sys.exit(0)
