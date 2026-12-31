from .common import *  # noqa: F401,F403
from .net import bytes_to_mac, get_vendor, mac_to_bytes
from .ui import C, SEP2, _SEC_COL, _hit, color




# ═══════════════════════════════════════════════════════════════
#  ARP FRAME BUILDER
# ═══════════════════════════════════════════════════════════════

class ARPFrame:
    """
    Represents a complete ARP frame:
      Ethernet header (14B) + ARP header (28B) + padding to 60B min.
    """
    def __init__(self, eth_dst, eth_src,
                  hw_type, proto_type,
                  hw_len, proto_len,
                  operation,
                  sender_mac, sender_ip,
                  target_mac, target_ip,
                  frame_type="request"):
        self.eth_dst    = eth_dst      # bytes (6)
        self.eth_src    = eth_src      # bytes (6)
        self.sender_mac = sender_mac   # bytes (6)
        self.sender_ip  = sender_ip    # str
        self.target_mac = target_mac   # bytes (6)
        self.target_ip  = target_ip    # str
        self.operation  = operation    # int
        self.frame_type = frame_type
        self.hw_type    = hw_type
        self.proto_type = proto_type
        self.hw_len     = hw_len
        self.proto_len  = proto_len

        self.raw = self._build()
        self.ts  = datetime.now().strftime("%H:%M:%S")

    def _build(self) -> bytes:
        # Ethernet header (14 bytes)
        eth = struct.pack(
            "!6s6sH",
            self.eth_dst, self.eth_src,
            ETH_ARP)

        # ARP header (8 bytes)
        arp_hdr = struct.pack(
            "!HHBBH",
            self.hw_type,
            self.proto_type,
            self.hw_len,
            self.proto_len,
            self.operation)

        # ARP body (20 bytes)
        arp_body = (
            self.sender_mac +
            socket.inet_aton(self.sender_ip) +
            self.target_mac +
            socket.inet_aton(self.target_ip))

        raw = eth + arp_hdr + arp_body

        # Pad to minimum 60-byte Ethernet frame (NIC appends the 4B FCS)
        if len(raw) < MIN_FRAME:
            raw += b"\x00" * (MIN_FRAME - len(raw))
        return raw

    @property
    def eth_bytes(self): return self.raw[:14]

    @property
    def arp_bytes(self): return self.raw[14:42]

    @property
    def pad_bytes(self): return self.raw[42:]




# ═══════════════════════════════════════════════════════════════
#  ARP FRAME FACTORY FUNCTIONS
# ═══════════════════════════════════════════════════════════════

def build_arp_request(sender_mac: str,
                       sender_ip: str,
                       target_ip: str) -> ARPFrame:
    """Build a standard ARP Request (who has <target_ip>?)."""
    return ARPFrame(
        eth_dst    = BROADCAST,
        eth_src    = mac_to_bytes(sender_mac),
        hw_type    = HW_ETHERNET,
        proto_type = ETH_IPV4,
        hw_len     = 6,
        proto_len  = 4,
        operation  = ARP_REQUEST,
        sender_mac = mac_to_bytes(sender_mac),
        sender_ip  = sender_ip,
        target_mac = ZERO_MAC,
        target_ip  = target_ip,
        frame_type = "request")




def build_arp_reply(sender_mac: str,
                     sender_ip: str,
                     target_mac: str,
                     target_ip: str) -> ARPFrame:
    """Build an ARP Reply (<sender_ip> is at <sender_mac>)."""
    return ARPFrame(
        eth_dst    = mac_to_bytes(target_mac),
        eth_src    = mac_to_bytes(sender_mac),
        hw_type    = HW_ETHERNET,
        proto_type = ETH_IPV4,
        hw_len     = 6,
        proto_len  = 4,
        operation  = ARP_REPLY,
        sender_mac = mac_to_bytes(sender_mac),
        sender_ip  = sender_ip,
        target_mac = mac_to_bytes(target_mac),
        target_ip  = target_ip,
        frame_type = "reply")




def build_gratuitous(mac: str,
                      ip: str) -> ARPFrame:
    """
    Gratuitous ARP: sender IP == target IP.
    Broadcast — used for IP conflict detection and ARP cache update.
    """
    return ARPFrame(
        eth_dst    = BROADCAST,
        eth_src    = mac_to_bytes(mac),
        hw_type    = HW_ETHERNET,
        proto_type = ETH_IPV4,
        hw_len     = 6,
        proto_len  = 4,
        operation  = ARP_REQUEST,
        sender_mac = mac_to_bytes(mac),
        sender_ip  = ip,
        target_mac = ZERO_MAC,
        target_ip  = ip,   # spa == tpa
        frame_type = "gratuitous")




def build_arp_probe(sender_mac: str,
                     target_ip: str) -> ARPFrame:
    """
    ARP Probe: sender IP = 0.0.0.0.
    Used before IP assignment (RFC 5227).
    """
    return ARPFrame(
        eth_dst    = BROADCAST,
        eth_src    = mac_to_bytes(sender_mac),
        hw_type    = HW_ETHERNET,
        proto_type = ETH_IPV4,
        hw_len     = 6,
        proto_len  = 4,
        operation  = ARP_REQUEST,
        sender_mac = mac_to_bytes(sender_mac),
        sender_ip  = "0.0.0.0",
        target_mac = ZERO_MAC,
        target_ip  = target_ip,
        frame_type = "probe")




def _hex_dump(data: bytes, label: str = "",
               col: str = C.WHITE, indent: int = 2):
    """Print a colored hex + ASCII dump of data."""
    pad = " " * indent
    if label:
        print(color(f"{pad}┌─ {label}", C.YELLOW + C.BOLD))
    for i in range(0, len(data), 16):
        chunk  = data[i:i+16]
        hex_p  = " ".join(f"{b:02x}" for b in chunk)
        asc_p  = "".join(
            chr(b) if 0x20 <= b <= 0x7E else "."
            for b in chunk)
        offset = color(f"0x{i:04x}", C.DIM)
        hex_s  = color(f"{hex_p:<47}", col)
        asc_s  = color(f"│ {asc_p}", C.DIM)
        print(f"{pad}  {offset}  {hex_s}  {asc_s}")




def print_frame(frame: ARPFrame):
    """Pretty-print a full ARP frame with hex dumps and field summary."""
    op_name = {1: "REQUEST", 2: "REPLY"}.get(
        frame.operation, str(frame.operation))
    ftype  = frame.frame_type.upper()
    vendor = get_vendor(bytes_to_mac(frame.sender_mac))

    print()
    print(SEP2)
    print(color(
        f"  ┌─ ARP {ftype}  ·  {frame.ts}  "
        f"·  {len(frame.raw)} bytes",
        C.YELLOW + C.BOLD))
    print()

    _hex_dump(frame.eth_bytes,
               "Ethernet Header",
               _SEC_COL["Ethernet Header"])
    print()
    _hex_dump(frame.arp_bytes,
               "ARP Packet",
               _SEC_COL["ARP Packet"])
    if frame.pad_bytes:
        print()
        _hex_dump(frame.pad_bytes,
                   f"Padding ({len(frame.pad_bytes)}B)",
                   _SEC_COL["Padding"])
    print()

    # Field summary
    print(color("  ┌─ FIELD SUMMARY", C.YELLOW + C.BOLD))
    _hit("Frame Type",  ftype, C.YELLOW)
    _hit("Operation",   f"{frame.operation} ({op_name})", C.CYAN)
    _hit("Eth Dst",     bytes_to_mac(frame.eth_dst).upper(), C.WHITE)
    _hit("Eth Src",     bytes_to_mac(frame.eth_src).upper(), C.WHITE)
    _hit("Sender MAC",  bytes_to_mac(frame.sender_mac).upper(), C.GREEN)
    _hit("Sender IP",   frame.sender_ip, C.GREEN)
    _hit("Target MAC",  bytes_to_mac(frame.target_mac).upper(), C.WHITE)
    _hit("Target IP",   frame.target_ip, C.WHITE)
    _hit("Vendor",      vendor, C.MAGENTA)
    _hit("Total Size",  f"{len(frame.raw)} bytes", C.GREEN)
    print()
    print(SEP2)
