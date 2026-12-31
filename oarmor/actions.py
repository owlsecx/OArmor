from .common import *  # noqa: F401,F403
from .arp import ARPFrame, _hex_dump, build_arp_probe, build_arp_reply, build_arp_request, build_gratuitous, print_frame
from .net import bytes_to_mac, get_vendor, iface_exists, is_valid_ip, is_valid_mac, print_interfaces
from .prompt import _ask, _ask_float, _ask_iface, _ask_int, _has_root
from .transport import open_l2_socket, save_frame, transmit_frame
from .ui import C, SEP, _err, _hit, _info, _ok, _raw_input, _warn, color, pause, show_banner




# ═══════════════════════════════════════════════════════════════
#  POST-CRAFT OPTIONS
# ═══════════════════════════════════════════════════════════════

def _post_craft(frame: ARPFrame):
    """Offer Transmit / Save options after crafting a frame."""
    print()
    print(SEP)
    print(f"  {color('[T]', C.GREEN)}  Transmit frame(s)"
          f"  {color('[S]', C.CYAN)}   Save to file")
    print(f"  {color('[Enter]', C.DIM)}  Skip")
    print()
    ch = _raw_input(color("[»] Action: ", C.CYAN)).strip().upper()

    if ch == "T":
        if not _has_root():
            _warn("Transmit requires root/sudo.")
        else:
            iface = _ask_iface()
            if not iface:
                _err("Interface cannot be empty.")
            elif not iface_exists(iface):
                _err(f"Interface '{iface}' not found.")
            else:
                count = _ask_int("Frames to send", default=1, min_val=1, max_val=9999)
                delay = _ask_float("Delay between frames (s)", default=0.0, min_val=0.0)
                sent  = transmit_frame(frame, iface, count, delay)
                if sent:
                    _ok(f"{sent} frame(s) sent via {iface}.")

    elif ch == "S":
        print()
        print(f"  {color('[1]', C.GREEN)} Binary (.bin)")
        print(f"  {color('[2]', C.GREEN)} Hex (.hex)")
        print(f"  {color('[3]', C.GREEN)} TXT report (.txt)")
        print(f"  {color('[4]', C.GREEN)} All formats")
        print(f"  {color('[5]', C.GREEN)} HTML report (.html)")
        fc  = _ask("Format", "4")
        fmt = {"1": "bin", "2": "hex",
               "3": "txt", "4": "all", "5": "html"}.get(fc, "all")
        save_frame(frame, fmt)

    print(SEP)




# ═══════════════════════════════════════════════════════════════
#  ACTION 1 — ARP REQUEST
# ═══════════════════════════════════════════════════════════════

def action_request():
    show_banner()
    print(color("  ┌─ CRAFT ARP REQUEST", C.YELLOW + C.BOLD))
    print()
    _info("Who has <target_ip>? Tell <sender_ip>")
    print()

    sender_mac = _ask("Sender MAC", "AA:BB:CC:DD:EE:FF")
    sender_ip  = _ask("Sender IP",  "192.168.1.10")
    target_ip  = _ask("Target IP",  "192.168.1.1")

    if not is_valid_mac(sender_mac):
        _err("Invalid MAC format."); pause(); return
    if not is_valid_ip(sender_ip):
        _err(f"Invalid Sender IP: {sender_ip}"); pause(); return
    if not is_valid_ip(target_ip):
        _err(f"Invalid Target IP: {target_ip}"); pause(); return

    try:
        frame = build_arp_request(sender_mac, sender_ip, target_ip)
    except Exception as e:
        _err(f"Frame build error: {e}"); pause(); return

    print_frame(frame)
    _post_craft(frame)
    pause()




# ═══════════════════════════════════════════════════════════════
#  ACTION 2 — ARP REPLY
# ═══════════════════════════════════════════════════════════════

def action_reply():
    show_banner()
    print(color("  ┌─ CRAFT ARP REPLY", C.YELLOW + C.BOLD))
    print()
    _info("<sender_ip> is at <sender_mac>")
    _warn("Sending spoofed replies = ARP poisoning.")
    _warn("Authorised testing only.")
    print()

    sender_mac = _ask("Sender MAC (replying device)", "AA:BB:CC:DD:EE:FF")
    sender_ip  = _ask("Sender IP  (replying device)", "192.168.1.1")
    target_mac = _ask("Target MAC (victim device)",   "11:22:33:44:55:66")
    target_ip  = _ask("Target IP  (victim device)",   "192.168.1.100")

    for mac in (sender_mac, target_mac):
        if not is_valid_mac(mac):
            _err(f"Invalid MAC: {mac}"); pause(); return
    for ip in (sender_ip, target_ip):
        if not is_valid_ip(ip):
            _err(f"Invalid IP: {ip}"); pause(); return

    try:
        frame = build_arp_reply(sender_mac, sender_ip,
                                 target_mac, target_ip)
    except Exception as e:
        _err(f"Frame build error: {e}"); pause(); return

    print_frame(frame)
    _post_craft(frame)
    pause()




# ═══════════════════════════════════════════════════════════════
#  ACTION 3 — GRATUITOUS ARP
# ═══════════════════════════════════════════════════════════════

def action_gratuitous():
    show_banner()
    print(color("  ┌─ CRAFT GRATUITOUS ARP", C.YELLOW + C.BOLD))
    print()
    _info("Sender IP == Target IP (broadcast).")
    _info("Used for: IP conflict detection,")
    _info("          ARP cache update,")
    _info("          failover announcements.")
    print()

    mac = _ask("MAC address", "AA:BB:CC:DD:EE:FF")
    ip  = _ask("IP address",  "192.168.1.10")

    if not is_valid_mac(mac):
        _err("Invalid MAC."); pause(); return
    if not is_valid_ip(ip):
        _err("Invalid IP."); pause(); return

    try:
        frame = build_gratuitous(mac, ip)
    except Exception as e:
        _err(f"Frame build error: {e}"); pause(); return

    print_frame(frame)
    _post_craft(frame)
    pause()




# ═══════════════════════════════════════════════════════════════
#  ACTION 4 — ARP PROBE
# ═══════════════════════════════════════════════════════════════

def action_probe():
    show_banner()
    print(color("  ┌─ CRAFT ARP PROBE", C.YELLOW + C.BOLD))
    print()
    _info("Sender IP = 0.0.0.0  (RFC 5227).")
    _info("Used before IP assignment to check")
    _info("if address is already in use.")
    print()

    sender_mac = _ask("Your MAC",    "AA:BB:CC:DD:EE:FF")
    target_ip  = _ask("IP to probe", "192.168.1.50")

    if not is_valid_mac(sender_mac):
        _err("Invalid MAC."); pause(); return
    if not is_valid_ip(target_ip):
        _err("Invalid IP."); pause(); return

    try:
        frame = build_arp_probe(sender_mac, target_ip)
    except Exception as e:
        _err(f"Frame build error: {e}"); pause(); return

    print_frame(frame)
    _post_craft(frame)
    pause()




# ═══════════════════════════════════════════════════════════════
#  ACTION 5 — ARP DECODE
# ═══════════════════════════════════════════════════════════════

def action_decode():
    show_banner()
    print(color("  ┌─ DECODE ARP FRAME", C.YELLOW + C.BOLD))
    print()
    _info("Paste raw hex bytes of an ARP frame.")
    _info("Example: ff ff ff ff ff ff aa bb cc dd ee ff 08 06 …")
    print()

    raw_hex = _raw_input(
        color("[»] Hex: ", C.CYAN)
    ).strip()
    # Accept common separators: spaces, colons, dashes, 0x, newlines, commas
    raw_hex = re.sub(r"(?i)0x", "", raw_hex)
    raw_hex = re.sub(r"[^0-9a-fA-F]", "", raw_hex)

    if not raw_hex:
        _err("No input."); pause(); return

    if len(raw_hex) % 2 != 0:
        _err("Odd number of hex digits — incomplete byte."); pause(); return

    try:
        raw = bytes.fromhex(raw_hex)
    except ValueError:
        _err("Invalid hex string — only hex characters allowed.")
        pause(); return

    if len(raw) < 42:
        _err(f"Too short ({len(raw)}B) — need ≥ 42 bytes "
             "(14 Ethernet + 28 ARP).")
        pause(); return

    print()
    print(color("  ┌─ ETHERNET HEADER  (14 bytes)", C.YELLOW + C.BOLD))

    dst_mac  = bytes_to_mac(raw[0:6])
    src_mac  = bytes_to_mac(raw[6:12])
    eth_type = struct.unpack("!H", raw[12:14])[0]

    _hit("Dst MAC",    dst_mac.upper(), C.WHITE)
    _hit("Src MAC",    src_mac.upper(), C.WHITE)
    _hit("Vendor",     get_vendor(src_mac), C.MAGENTA)
    _hit("EtherType",
          f"0x{eth_type:04x}" + (" (ARP)" if eth_type == ETH_ARP else ""),
          C.CYAN)
    _hex_dump(raw[:14], col=C.ORANGE)

    if eth_type != ETH_ARP:
        _warn("Not an ARP frame (EtherType != 0x0806).")
        pause(); return

    print()
    print(color("  ┌─ ARP PACKET  (28 bytes)", C.YELLOW + C.BOLD))

    (hw_type, proto_type,
     hw_len, proto_len,
     operation) = struct.unpack("!HHBBH", raw[14:22])

    sender_mac = bytes_to_mac(raw[22:28])
    sender_ip  = socket.inet_ntoa(raw[28:32])
    target_mac = bytes_to_mac(raw[32:38])
    target_ip  = socket.inet_ntoa(raw[38:42])

    op_name = {1: "REQUEST", 2: "REPLY"}.get(
        operation, f"UNKNOWN ({operation})")

    fields = [
        ("HW Type",      f"{hw_type}"
                         + (" (Ethernet)" if hw_type == 1 else "")),
        ("Proto Type",   f"0x{proto_type:04x}"
                         + (" (IPv4)" if proto_type == ETH_IPV4 else "")),
        ("HW Addr Len",  hw_len),
        ("Proto Len",    proto_len),
        ("Operation",    f"{operation} ({op_name})"),
        ("Sender MAC",   sender_mac.upper()),
        ("Sender IP",    sender_ip),
        ("Sender Vendor", get_vendor(sender_mac)),
        ("Target MAC",   target_mac.upper()),
        ("Target IP",    target_ip),
    ]
    for k, v in fields:
        _hit(k, v, C.WHITE)
    _hex_dump(raw[14:42], col=C.CYAN)

    if len(raw) > 42:
        pad = raw[42:]
        print()
        print(color(f"  ┌─ PADDING / EXTRA  ({len(pad)}B)",
                    C.YELLOW + C.BOLD))
        _hex_dump(pad, col=C.DIM)

    # Special detection
    print()
    if sender_ip == "0.0.0.0":
        _warn("ARP Probe detected (sender IP = 0.0.0.0)")
    elif sender_ip == target_ip:
        _warn("Gratuitous ARP detected (sender IP == target IP)")
    if operation == ARP_REPLY and target_mac == "ff:ff:ff:ff:ff:ff":
        _warn("Broadcast ARP Reply — possible ARP poisoning")
    if hw_len != 6:
        _warn(f"Unusual HW address length: {hw_len} (expected 6)")
    if proto_len != 4:
        _warn(f"Unusual proto address length: {proto_len} (expected 4)")

    pause()




# ═══════════════════════════════════════════════════════════════
#  ACTION 6 — ARP SWEEP (who-has)
# ═══════════════════════════════════════════════════════════════

def action_sweep():
    show_banner()
    print(color("  ┌─ ARP SWEEP  (who-has)", C.YELLOW + C.BOLD))
    print()
    _info("Sends ARP requests to a range of IPs.")
    _info("Requires root + correct interface.")
    print()

    if not _has_root():
        _warn("ARP sweep requires root/sudo.")
        _info("Running in craft-only mode (no transmit).")
        print()

    sender_mac = _ask("Your MAC", "AA:BB:CC:DD:EE:FF")
    sender_ip  = _ask("Your IP",  "192.168.1.10")

    if not is_valid_mac(sender_mac):
        _err("Invalid MAC format."); pause(); return
    if not is_valid_ip(sender_ip):
        _err("Invalid Sender IP."); pause(); return

    print()
    print(f"  {color('[1]', C.GREEN)} IP Range"
          f"  {color('[2]', C.GREEN)} CIDR")
    mode = _ask("Mode", "1")

    targets = []
    try:
        if mode == "1":
            s  = _ask("Start IP", "192.168.1.1")
            e  = _ask("End IP",   "192.168.1.254")
            if not is_valid_ip(s) or not is_valid_ip(e):
                _err("Invalid start/end IP."); pause(); return
            si = int(ipaddress.IPv4Address(s))
            ei = int(ipaddress.IPv4Address(e))
            if si > ei:
                _err("Start IP must be ≤ End IP.")
                pause(); return
            targets = [str(ipaddress.IPv4Address(i))
                       for i in range(si, ei + 1)]
        else:
            cidr = _ask("CIDR", "192.168.1.0/24")
            net  = ipaddress.ip_network(cidr, strict=False)
            targets = [str(h) for h in net.hosts()]
    except Exception as ex:
        _err(str(ex)); pause(); return

    if not targets:
        _err("No targets."); pause(); return

    _info(f"Target count: {len(targets)} host(s).")

    if len(targets) > 1024:
        _warn(f"Large sweep ({len(targets)} hosts). This may take a while.")

    iface = ""
    live_sock = None
    if _has_root():
        iface = _ask_iface()
        if iface and not iface_exists(iface):
            _err(f"Interface '{iface}' not found."); pause(); return

    delay = _ask_float("Delay between frames (s)", default=0.05, min_val=0.0)

    _info(f"Sweeping {len(targets)} hosts …")
    print()
    print(color("  ┌─ CRAFTING FRAMES", C.YELLOW + C.BOLD))
    print()

    frames = []
    sent   = 0
    errors = 0

    # Open one persistent socket for the whole sweep (efficiency).
    if _has_root() and iface:
        try:
            live_sock = open_l2_socket(iface)
        except PermissionError:
            _err("Permission denied — run as root/sudo.")
            live_sock = None
        except OSError as e:
            _err(f"Socket error: {e}")
            live_sock = None

    try:
        for ip in targets:
            try:
                f = build_arp_request(sender_mac, sender_ip, ip)
                frames.append((ip, f))

                if live_sock is not None:
                    try:
                        live_sock.send(f.raw)
                        sent += 1
                        status = color("sent", C.GREEN)
                    except OSError as e:
                        errors += 1
                        status = color(f"fail ({e.errno})", C.RED)
                else:
                    status = color("crafted", C.CYAN)

                print(f"  {color('[»]', C.DIM)}"
                      f"  {color(ip, C.WHITE):<18}"
                      f"  {status}")

                if delay > 0:
                    time.sleep(delay)

            except Exception as ex:
                _err(f"Error for {ip}: {ex}")
                errors += 1
    except KeyboardInterrupt:
        print()
        _warn("Sweep interrupted by user.")
    finally:
        if live_sock is not None:
            live_sock.close()

    print()
    print(SEP)
    _ok(f"{len(frames)} frames crafted.")
    if live_sock is not None or (_has_root() and iface):
        _ok(f"{sent} frames transmitted via {iface}.")
    if errors:
        _warn(f"{errors} error(s) encountered during sweep.")
    print(SEP)
    pause()




# ═══════════════════════════════════════════════════════════════
#  ACTION 7 — INTERFACES
# ═══════════════════════════════════════════════════════════════

def action_interfaces():
    show_banner()
    print(color("  ┌─ NETWORK INTERFACES", C.YELLOW + C.BOLD))
    print()
    print_interfaces()
    print()
    _info("Use an interface name (or index) when transmitting.")
    pause()
