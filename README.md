<h1 align="center">🦉 OSubStorm</h1>

<p align="center"><b>Subdomain & DNS Intelligence Harvester</b></p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Linux-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Category-ORecon-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/License-GPL--3.0--only-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Python-3.8%2B-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/OwlSec-Toolkit-0a0a0a?style=flat-square&labelColor=b30000" alt="OwlSec Toolkit"/>
  <img src="https://img.shields.io/badge/Version-2.0.0-0a0a0a?style=flat-square&labelColor=b30000"/>
</p>

<p align="center">
  <a href="https://github.com/owlsecx/OSubStorm/releases/tag/v2.0.0"><b>⬇️ Download v2.0.0</b></a> ·
  <a href="https://owlsec.org"><b>owlsec.org</b></a>
</p>

---

> ⚠️ **AUTHORISED USE ONLY** — Use only on systems you own or have explicit written permission to test. Unauthorised use is illegal.

## 📌 Overview

OSubStorm is a passive subdomain and DNS intelligence harvester that aggregates results from public OSINT sources: crt.sh, Cert Spotter, HackerTarget, RapidDNS, URLScan.io, Anubis, Archive.org and Common Crawl, and with a key of your own AlienVault OTX, Shodan, VirusTotal and SecurityTrails. It resolves discovered hosts, probes them over HTTP, performs whois lookups and detects wildcards and CNAME records that lead nowhere (subdomain takeover). Results export to TXT, JSON, CSV or HTML with rate-limit awareness and multi-domain support.

---

## ✨ Features

- Passive aggregation from eight free sources, four more with a key of your own
- A source that does not answer is shown as failed, never as "0 results"
- DNS resolution, HTTP probing and whois lookup for discovered subdomains
- Wildcard detection; hints for dead CNAME records at GitHub, Heroku, AWS, Azure and others
- Comparison with an earlier harvest: new and gone names, other addresses
- Multi-domain input with a source selector and session history
- Command line for scripts, with exit codes
- Export to TXT, JSON, CSV and a self-contained HTML page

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
OSubStorm example.com --deep -o monday.json
OSubStorm example.com --deep --baseline monday.json -o changes.html   # exit code 3 when something changed
OSubStorm --file domains.txt --sources crt.sh,certspotter -o names.txt
OSubStorm --compare monday.json friday.json
OSubStorm --whois example.com
OSubStorm --list-sources     # sources and their keys
OSubStorm --self-test        # offline self-test

# without installing:
python3 -m osubstorm --help
```

Keys for the optional sources are read from the environment:
`OTX_API_KEY`, `SHODAN_API_KEY`, `VT_API_KEY`, `SECURITYTRAILS_API_KEY`.

The harvest asks only the sources above (and one DNS question for the wildcard check).
`--resolve` and `--deep` look the names up and open them, which the target can see.

## 🗂️ Project layout

A Python package (`osubstorm/`): `cli`, `compare`, `constants`, `deps`, `dns`, `entry_point`, `export`, `harvester`, `help`, `history`, `htmlkit`, `http_probe`, `menu`, `modules`, `output_path`, `progress`, `results`, `session`, `sources`, `ui`, `whois`, `wildcard`.

---

## 🤝 Feedback and security

Report suspected vulnerabilities privately to **team@owlsec.org**. See the [security policy](https://github.com/owlsecx/owl-os/blob/main/SECURITY.md).

For non-security bugs and suggestions, [open an issue](https://github.com/owlsecx/OSubStorm/issues). Pull requests are welcome.

---

## 📦 Part of OwlSec Toolkit

This tool is part of the [OwlSec collection](https://github.com/owlsecx/owl-os#tools) of 313 open-source tools. [Owl OS 1.0 Security Core](https://owlsec.org) includes 275+ original tools and 100+ industry-standard tools.

🔗 [owlsec.org](https://owlsec.org)

---

## ©️ License

© 2026 Khaled.s.Haddad / Owlsec LLC

Released under the [GNU General Public License v3.0 only](LICENSE) (SPDX: `GPL-3.0-only`).
