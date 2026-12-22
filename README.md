<h1 align="center">🦉 OSubStorm</h1>

<p align="center"><b>Subdomain & DNS Intelligence Harvester</b></p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Linux-0a0a0a?style=flat-square&labelColor=b30000" alt="Platform Linux"/>
  <img src="https://img.shields.io/badge/Category-ORecon-0a0a0a?style=flat-square&labelColor=b30000" alt="Category ORecon"/>
  <img src="https://img.shields.io/badge/License-GPL--3.0--only-0a0a0a?style=flat-square&labelColor=b30000" alt="License GPL-3.0-only"/>
  <img src="https://img.shields.io/badge/Python-3.8%2B-0a0a0a?style=flat-square&labelColor=b30000" alt="Python 3.8+"/>
  <img src="https://img.shields.io/badge/Version-1.0-0a0a0a?style=flat-square&labelColor=b30000" alt="Version 1.0"/>
</p>

<p align="center"><a href="https://owlsec.org"><b>owlsec.org</b></a></p>

---

> ⚠️ **AUTHORISED USE ONLY** — Use only on systems you own or have explicit written permission to test. Unauthorised use is illegal.

## 📌 Overview

OSubStorm is a passive subdomain and DNS intelligence harvester that aggregates results from many public OSINT sources such as crt.sh, HackerTarget, AlienVault OTX, RapidDNS, URLScan.io and Archive.org. It resolves discovered hosts, probes them over HTTP, performs whois lookups and detects wildcards and potential subdomain takeovers. Results export to TXT, JSON, CSV or HTML with rate-limit awareness and multi-domain support.

---

## ✨ Features

- Passive aggregation from crt.sh, HackerTarget, BufferOver, AlienVault OTX, RapidDNS, URLScan.io and more
- DNS resolution, HTTP probing and whois lookup for discovered subdomains
- Wildcard detection and subdomain-takeover hints
- Multi-domain input with a source selector and session history
- Rate-limit-aware requests with coloured output and progress bars
- Export to TXT, JSON, CSV and HTML with an optional auto-save

---

## ⚙️ Requirements

- **Linux**
- **Python 3.8+** and `requests`

## 📥 Install

```bash
git clone https://github.com/owlsecx/OSubStorm.git
cd OSubStorm
pip install .          # installs the `OSubStorm` command
# or run it without installing:
python3 -m osubstorm
```

## 🚀 Usage

```bash
OSubStorm                    # interactive menu
OSubStorm --self-test        # offline sandboxed self-test
OSubStorm --version

# without installing:
python3 -m osubstorm --help
```

## 🗂️ Project layout

A Python package (`osubstorm/`): `constants`, `deps`, `dns`, `entry_point`, `export`, `harvester`, `help`, `history`, `http_probe`, `menu`, `modules`, `output_path`, `progress`, `results`, `session`, `sources`, `ui`, `whois`, `wildcard`.

## 🤝 Feedback and security

Report suspected vulnerabilities privately to **team@owlsec.org**. See the [security policy](https://github.com/owlsecx/owl-os/blob/main/SECURITY.md).

For non-security bugs and suggestions, [open an issue](https://github.com/owlsecx/OSubStorm/issues).

See [TRUST.md](https://github.com/owlsecx/owl-os/blob/main/TRUST.md) for release verification and licensing information.

## 📦 Part of OwlSec Toolkit

This tool is part of the [OwlSec collection](https://github.com/owlsecx/owl-os#tools) of 313 open-source tools. [Owl OS 1.0 Security Core](https://owlsec.org) includes 275+ original tools and 100+ industry-standard tools.

## ©️ License

© 2026 Khaled.s.Haddad / Owlsec LLC — [GNU General Public License v3.0 only](LICENSE) (SPDX: `GPL-3.0-only`).
