#!/usr/bin/env python3
# ============================================================
#  Tool      : OArmor — ARP Packet Crafter & Network Prober
#  Category  : ONetwork / Layer 2
#  Purpose   : Craft and transmit ARP Request / Reply /
#              Gratuitous / Probe frames. Network ARP sweep,
#              OUI vendor lookup, hex decode, colored dump,
#              Binary + Hex + TXT + HTML export.
#  Developer : khaled.s.haddad
#  Website   : owlsec.org
#  Version   : v2.0.0
#  Year      : 2026
# ============================================================
#
#  No external dependencies (standard library only)
#  Transmission requires root / administrator privileges.
#
#  AUTHORISED DEFENSIVE USE ONLY
#
# ============================================================

import os
import sys
import re
import time
import struct
import socket
import argparse
import ipaddress
from datetime import datetime
from pathlib import Path




# ═══════════════════════════════════════════════════════════════
#  IDENTITY
# ═══════════════════════════════════════════════════════════════

TOOL    = "OArmor"


VERSION = "v2.0.0"


DEV     = "khaled.s.haddad"


SITE    = "owlsec.org"


YEAR    = "2026"



REPORT_DIR = Path("oarmor_reports")



# ARP operation codes
ARP_REQUEST    = 1


ARP_REPLY      = 2


ARP_GRATUITOUS = "gratuitous"   # request with spa==tpa


ARP_PROBE      = "probe"        # request with spa=0.0.0.0



# Ethernet constants
ETH_ARP      = 0x0806


ETH_IPV4     = 0x0800


HW_ETHERNET  = 1


BROADCAST    = b"\xff\xff\xff\xff\xff\xff"


ZERO_MAC     = b"\x00\x00\x00\x00\x00\x00"


MIN_FRAME    = 60   # minimum Ethernet frame on the wire (excluding 4B FCS)




# ═══════════════════════════════════════════════════════════════
#  OUI VENDOR DATABASE (50+ entries)
# ═══════════════════════════════════════════════════════════════

OUI_DB = {
    "00:50:56": "VMware",       "00:0C:29": "VMware",
    "00:05:69": "VMware",       "08:00:27": "VirtualBox",
    "52:54:00": "QEMU/KVM",     "00:16:3E": "Xen",
    "B8:27:EB": "Raspberry Pi", "DC:A6:32": "Raspberry Pi 4",
    "E4:5F:01": "Raspberry Pi", "F0:18:98": "Apple",
    "A4:C3:61": "Apple",        "3C:D0:F8": "Apple",
    "8C:85:90": "Apple",        "00:00:0C": "Cisco",
    "00:1A:A1": "Cisco",        "C8:9C:1D": "Cisco",
    "4C:5E:0C": "MikroTik",     "D4:CA:6D": "MikroTik",
    "50:C7:BF": "TP-Link",      "14:CC:20": "TP-Link",
    "EC:08:6B": "TP-Link",      "20:4E:7F": "Netgear",
    "C0:FF:D4": "Netgear",      "10:BF:48": "ASUS",
    "AC:9E:17": "ASUS",         "00:1B:21": "Intel",
    "8C:EC:4B": "Intel",        "50:01:BB": "Samsung",
    "8C:77:12": "Samsung",      "00:18:82": "Huawei",
    "54:89:98": "Huawei",       "44:19:B6": "Hikvision",
    "BC:AD:28": "Hikvision",    "90:02:A9": "Dahua",
    "E0:50:8B": "Dahua",        "00:E0:4C": "Realtek",
    "14:18:77": "Dell",         "F8:DB:88": "Dell",
    "3C:D9:2B": "HP",           "9C:8E:99": "HP",
    "00:17:F2": "Apple",        "74:4D:28": "MikroTik",
    "F4:42:8F": "Samsung",      "AC:E2:15": "Huawei",
    "A4:C3:F0": "Intel",        "04:92:26": "ASUS",
}

__all__ = ['ARP_GRATUITOUS', 'ARP_PROBE', 'ARP_REPLY', 'ARP_REQUEST', 'BROADCAST', 'DEV', 'ETH_ARP', 'ETH_IPV4', 'HW_ETHERNET', 'MIN_FRAME', 'OUI_DB', 'Path', 'REPORT_DIR', 'SITE', 'TOOL', 'VERSION', 'YEAR', 'ZERO_MAC', 'argparse', 'datetime', 'ipaddress', 'os', 're', 'socket', 'struct', 'sys', 'time']

