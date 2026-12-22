<h1 align="center">🦉 OArmor</h1>

<p align="center"><b>ARP Packet Crafter &amp; Network Prober</b></p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Linux-0a0a0a?style=flat-square&labelColor=b30000" alt="Platform Linux"/>
  <img src="https://img.shields.io/badge/Category-ONet-0a0a0a?style=flat-square&labelColor=b30000" alt="Category ONet"/>
  <img src="https://img.shields.io/badge/License-GPL--3.0--only-0a0a0a?style=flat-square&labelColor=b30000" alt="License GPL-3.0-only"/>
  <img src="https://img.shields.io/badge/Python%203-0a0a0a?style=flat-square&labelColor=b30000" alt="Python 3"/>
  <img src="https://img.shields.io/badge/Deps-stdlib%20only-0a0a0a?style=flat-square&labelColor=b30000" alt="Deps stdlib only"/>
  <img src="https://img.shields.io/badge/OwlSec-Toolkit-0a0a0a?style=flat-square&labelColor=b30000" alt="OwlSec Toolkit"/>
  <img src="https://img.shields.io/badge/Version-1.0-0a0a0a?style=flat-square&labelColor=b30000" alt="Version 1.0"/>
</p>

<p align="center">
  <a href="https://github.com/owlsecx/OArmor/releases/tag/v1.0"><b>⬇️ Download v1.0</b></a> ·
  <a href="https://owlsec.org"><b>owlsec.org</b></a>
</p>

---

> ⚠️ **AUTHORISED USE ONLY** — Use only on networks you own or are authorised to test. Unauthorised use is illegal.

---

## 📌 Overview

> 🔓 **OArmor is fully open source.** The complete source code is published in this
> repository under the GNU GPL-3.0. Nothing is hidden: read it, build it, audit it.

OArmor builds raw ARP frames byte by byte and puts them on the wire — or decodes ones you paste in. It's a small, hands-on tool for learning how ARP actually works and for testing how a segment reacts to requests, replies, gratuitous announcements and probes. No Scapy, no third-party packages: it packs the Ethernet and ARP headers itself with `struct` and opens an `AF_PACKET` socket directly.

---

## ✨ Features

| Mode | What it does |
|------|--------------|
| **Request**     | standard "who-has" ARP request |
| **Reply**       | unicast ARP reply (the building block of ARP spoofing — test only) |
| **Gratuitous**  | unsolicited announcement of a MAC↔IP binding |
| **Probe**       | RFC 5227 address-conflict probe |
| **Decode**      | paste raw hex, get a labelled Ethernet + ARP breakdown with vendor lookup |
| **Sweep**       | walk a subnet with requests to map live hosts |

Every crafted frame can be printed as an annotated hex dump, saved (`.bin` / `.hex` / `.txt`), or transmitted (needs root for the raw socket).

---

## ⚙️ Requirements

- **Linux**
- Python 3.8+ (standard library only)

---

## 📥 Install / Download

**Prebuilt Linux x86-64 binary** — download `OArmor` from the
[v1.0 release](https://github.com/owlsecx/OArmor/releases/tag/v1.0):

```bash
chmod +x OArmor
./OArmor
```

**From source:**

```bash
git clone https://github.com/owlsecx/OArmor.git
cd OArmor
python3 OArmor --help
```

---

## 🚀 Usage

```bash
python3 OArmor              # interactive menu — the main interface
python3 OArmor -i           # list detected interfaces and exit
python3 OArmor --version
```

Transmitting requires `sudo` (raw L2 sockets). Crafting, decoding and saving do not.

Run `./OArmor` with no arguments for the interactive menu where available. `--help` lists every option.

---

## 🗂️ Project layout

```
LICENSE
README.md
pyproject.toml
.gitignore
OArmor
oarmor/
oarmor/__init__.py
oarmor/__main__.py
oarmor/actions.py
oarmor/arp.py
oarmor/cli.py
oarmor/common.py
oarmor/net.py
oarmor/prompt.py
oarmor/transport.py
oarmor/ui.py
```

---

## 🔍 Transparency

OArmor is fully open source: the complete code is in this repository, so you can read
exactly what it does. **No telemetry, no analytics, no licence check-in.** Verify it
yourself — read the source.

Release signing, GPL compliance and vulnerability reporting:
[**TRUST.md**](https://github.com/owlsecx/owl-os/blob/main/TRUST.md)

---

## 🤝 Feedback and security

Report suspected vulnerabilities privately to **team@owlsec.org**. See the [security policy](https://github.com/owlsecx/owl-os/blob/main/SECURITY.md).

For non-security bugs and suggestions, [open an issue](https://github.com/owlsecx/OArmor/issues). Pull requests are welcome.

---

## 📦 Part of OwlSec Toolkit

This tool is part of the [OwlSec collection](https://github.com/owlsecx/owl-os#tools) of 313 open-source tools. [Owl OS 1.0 Security Core](https://owlsec.org) includes 275+ original tools and 100+ industry-standard tools.

🔗 [owlsec.org](https://owlsec.org)

---

## ©️ License

© 2026 Khaled.s.Haddad / Owlsec LLC

Released under the [GNU General Public License v3.0 only](LICENSE) (SPDX: `GPL-3.0-only`).
