from .common import *  # noqa: F401,F403
from .ui import C, _warn, color




def get_vendor(mac: str) -> str:
    """Lookup OUI vendor from a MAC address string."""
    cleaned = re.sub(r"[^A-F0-9]", "", mac.upper())[:6]
    if len(cleaned) == 6:
        oui = ":".join(cleaned[i:i+2] for i in range(0, 6, 2))
        # Locally-administered / multicast hints when unknown
        vendor = OUI_DB.get(oui)
        if vendor:
            return vendor
        try:
            first = int(cleaned[0:2], 16)
            if first & 0x01:
                return "Unknown (multicast/broadcast)"
            if first & 0x02:
                return "Unknown (locally administered)"
        except ValueError:
            pass
        return "Unknown Vendor"
    return "Unknown Vendor"




# ═══════════════════════════════════════════════════════════════
#  MAC / IP HELPERS
# ═══════════════════════════════════════════════════════════════

def mac_to_bytes(mac: str) -> bytes:
    """Convert MAC string (with : or -) to 6 bytes."""
    try:
        raw = bytes.fromhex(mac.replace(":", "").replace("-", "").strip())
        if len(raw) != 6:
            raise ValueError("MAC must be 6 bytes")
        return raw
    except ValueError:
        raise ValueError(f"Invalid MAC: {mac}")



def bytes_to_mac(b: bytes) -> str:
    """Convert 6 bytes to colon-separated lowercase MAC string."""
    return ":".join(f"{x:02x}" for x in b)



def is_valid_mac(mac: str) -> bool:
    """Return True if mac matches XX:XX:XX:XX:XX:XX or XX-XX-XX-XX-XX-XX."""
    return bool(re.match(
        r"^([0-9a-fA-F]{2}[:\-]){5}[0-9a-fA-F]{2}$",
        mac.strip()))



def is_valid_ip(ip: str) -> bool:
    """Return True if ip is a valid dotted-decimal IPv4 address."""
    try:
        ipaddress.IPv4Address(ip.strip())
        return True
    except Exception:
        return False




# ═══════════════════════════════════════════════════════════════
#  INTERFACE HELPERS (Linux)
# ═══════════════════════════════════════════════════════════════

def list_interfaces() -> list:
    """Return list of (index, name) network interfaces."""
    try:
        return socket.if_nameindex()
    except Exception:
        return []



def get_iface_mac(iface: str) -> str:
    """Read an interface MAC from sysfs; return '' on failure."""
    try:
        p = Path(f"/sys/class/net/{iface}/address")
        if p.exists():
            mac = p.read_text().strip()
            if is_valid_mac(mac):
                return mac
    except Exception:
        pass
    return ""



def get_iface_ip(iface: str) -> str:
    """Return the IPv4 address bound to an interface, or '' on failure."""
    try:
        import fcntl
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            packed = struct.pack("256s", iface.encode()[:15])
            ip = socket.inet_ntoa(
                fcntl.ioctl(s.fileno(), 0x8915, packed)[20:24])  # SIOCGIFADDR
            return ip
        finally:
            s.close()
    except Exception:
        return ""



def iface_exists(iface: str) -> bool:
    return any(name == iface for _, name in list_interfaces())



def print_interfaces():
    ifaces = list_interfaces()
    if not ifaces:
        _warn("No network interfaces detected.")
        return
    for idx, name in ifaces:
        mac = get_iface_mac(name) or "--"
        ip  = get_iface_ip(name) or "--"
        print(f"  {color('[%d]' % idx, C.CYAN)}  "
              f"{color(name, C.WHITE):<16}  "
              f"{color('mac', C.DIM)} {mac:<18}  "
              f"{color('ip', C.DIM)} {ip}")
