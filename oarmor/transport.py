from .common import *  # noqa: F401,F403
from .htmlkit import html_page, html_table
from .arp import ARPFrame
from .net import bytes_to_mac, iface_exists
from .ui import _err, _ok, _warn




# ═══════════════════════════════════════════════════════════════
#  TRANSMIT
# ═══════════════════════════════════════════════════════════════

def open_l2_socket(iface: str):
    """Open and bind a Layer-2 raw socket on iface (Linux AF_PACKET)."""
    if not hasattr(socket, "AF_PACKET"):
        raise OSError("AF_PACKET not supported on this platform (Linux only).")
    sock = socket.socket(
        socket.AF_PACKET,
        socket.SOCK_RAW,
        socket.htons(ETH_ARP))
    sock.bind((iface.strip(), 0))
    return sock




def transmit_frame(frame: ARPFrame,
                    iface: str,
                    count: int = 1,
                    delay: float = 0.0) -> int:
    """
    Send raw ARP frame(s) via Layer 2 socket.
    Requires root / AF_PACKET support (Linux).
    Returns number of frames successfully sent.
    """
    if not iface or not iface.strip():
        _err("No interface specified.")
        return 0

    if not iface_exists(iface.strip()):
        _err(f"Interface '{iface}' not found.")
        return 0

    sent = 0
    sock = None
    try:
        sock = open_l2_socket(iface)
        for i in range(count):
            sock.send(frame.raw)
            sent += 1
            if delay > 0 and i < count - 1:
                time.sleep(delay)
    except PermissionError:
        _err("Permission denied — run as root/sudo.")
    except OSError as e:
        _err(f"Socket error: {e}")
    except Exception as e:
        _err(f"Transmit error: {e}")
    finally:
        if sock:
            sock.close()
    return sent




# ═══════════════════════════════════════════════════════════════
#  SAVE FRAME
# ═══════════════════════════════════════════════════════════════

def frame_page(frame: ARPFrame) -> str:
    """HTML report of one frame."""
    op_name = {1: "REQUEST", 2: "REPLY"}.get(frame.operation, str(frame.operation))
    body = "<h2>Fields</h2>\n" + html_table(("Field", "Value"), [
        ("Operation", f"{frame.operation} ({op_name})"),
        ("Ethernet source", bytes_to_mac(frame.eth_src)),
        ("Ethernet destination", bytes_to_mac(frame.eth_dst)),
        ("Sender MAC", bytes_to_mac(frame.sender_mac)), ("Sender IP", frame.sender_ip),
        ("Target MAC", bytes_to_mac(frame.target_mac)), ("Target IP", frame.target_ip),
        ("Size", f"{len(frame.raw)} bytes")])
    parts = [("Ethernet header", frame.raw[:14]), ("ARP packet", frame.raw[14:42]),
             ("Padding", frame.raw[42:])]
    body += "<h2>Bytes</h2>\n" + html_table(("Part", "Offset", "Hex"), [
        (name, f"0x{i:04x}", (data[i:i+16].hex(" "), "b"))
        for name, data in parts for i in range(0, len(data), 16)])
    return html_page(TOOL, VERSION, f"{DEV} · {SITE}", "ARP Frame Report",
                     [("Type", frame.frame_type.upper()), ("Time", frame.ts)], body)


def save_frame(frame: ARPFrame, fmt: str):
    """Save the frame to oarmor_reports/ in bin, hex, txt, html, or all formats."""
    try:
        REPORT_DIR.mkdir(exist_ok=True)
    except OSError as e:
        _err(f"Cannot create report directory: {e}")
        return
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    saved = []

    try:
        if fmt in ("bin", "all"):
            out = REPORT_DIR / f"oarmor_{stamp}.bin"
            out.write_bytes(frame.raw)
            saved.append(str(out))

        if fmt in ("hex", "all"):
            out  = REPORT_DIR / f"oarmor_{stamp}.hex"
            hex_s = " ".join(f"{b:02x}" for b in frame.raw)
            out.write_text(
                f"# {TOOL} {VERSION}  ·  {DEV}  ·  {SITE}\n"
                f"# Type      : {frame.frame_type}\n"
                f"# Sender    : {bytes_to_mac(frame.sender_mac)}"
                f"  {frame.sender_ip}\n"
                f"# Target    : {frame.target_ip}\n"
                f"# Size      : {len(frame.raw)} bytes\n"
                f"# Time      : {frame.ts}\n\n"
                f"{hex_s}\n",
                encoding="utf-8")
            saved.append(str(out))

        if fmt in ("txt", "all"):
            out     = REPORT_DIR / f"oarmor_{stamp}.txt"
            op_name = {1: "REQUEST", 2: "REPLY"}.get(
                frame.operation, str(frame.operation))
            lines = [
                f"{TOOL} {VERSION}  ·  {DEV}  ·  {SITE}",
                "=" * 62,
                f"Type       : {frame.frame_type.upper()}",
                f"Operation  : {frame.operation} ({op_name})",
                f"Sender MAC : {bytes_to_mac(frame.sender_mac)}",
                f"Sender IP  : {frame.sender_ip}",
                f"Target MAC : {bytes_to_mac(frame.target_mac)}",
                f"Target IP  : {frame.target_ip}",
                f"Size       : {len(frame.raw)} bytes",
                f"Time       : {frame.ts}",
                "=" * 62, "",
                "── Ethernet Header (14B) ──",
            ]
            for i in range(0, 14, 16):
                chunk = frame.raw[i:i+16]
                hex_p = " ".join(f"{b:02x}" for b in chunk)
                asc_p = "".join(
                    chr(b) if 0x20 <= b <= 0x7E else "." for b in chunk)
                lines.append(f"  0x{i:04x}  {hex_p:<47}  | {asc_p}")
            lines += ["", "── ARP Packet (28B) ──"]
            for i in range(0, 28, 16):
                chunk = frame.raw[14+i:14+i+16]
                hex_p = " ".join(f"{b:02x}" for b in chunk)
                asc_p = "".join(
                    chr(b) if 0x20 <= b <= 0x7E else "." for b in chunk)
                lines.append(f"  0x{i:04x}  {hex_p:<47}  | {asc_p}")
            if frame.pad_bytes:
                lines += ["", f"── Padding ({len(frame.pad_bytes)}B) ──"]
                for i in range(0, len(frame.pad_bytes), 16):
                    chunk = frame.pad_bytes[i:i+16]
                    hex_p = " ".join(f"{b:02x}" for b in chunk)
                    asc_p = "".join(
                        chr(b) if 0x20 <= b <= 0x7E else "." for b in chunk)
                    lines.append(f"  0x{i:04x}  {hex_p:<47}  | {asc_p}")
            lines += [
                "", "─" * 62,
                f"{TOOL}  ·  {DEV}  ·  {SITE}",
            ]
            out.write_text("\n".join(lines), encoding="utf-8")
            saved.append(str(out))

        if fmt in ("html", "all"):
            out = REPORT_DIR / f"oarmor_{stamp}.html"
            out.write_text(frame_page(frame), encoding="utf-8")
            saved.append(str(out))
    except OSError as e:
        _err(f"Write error: {e}")

    if saved:
        for p in saved:
            _ok(f"Saved → {p}")
    else:
        _warn("No files saved (unknown format).")
