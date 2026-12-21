#!/usr/bin/env python3
# ╔══════════════════════════════════════════════════════════════════════════╗
# ║                                                                          ║
# ║   ██████╗ ███████╗██╗   ██╗██████╗ ███████╗████████╗ ██████╗ ██████╗  ║
# ║  ██╔═══██╗██╔════╝██║   ██║██╔══██╗██╔════╝╚══██╔══╝██╔═══██╗██╔══██╗ ║
# ║  ██║   ██║███████╗██║   ██║██████╔╝███████╗   ██║   ██║   ██║██████╔╝ ║
# ║  ██║   ██║╚════██║██║   ██║██╔══██╗╚════██║   ██║   ██║   ██║██╔══██╗ ║
# ║  ╚██████╔╝███████║╚██████╔╝██████╔╝███████║   ██║   ╚██████╔╝██║  ██║ ║
# ║   ╚═════╝ ╚══════╝ ╚═════╝ ╚═════╝ ╚══════╝   ╚═╝    ╚═════╝ ╚═╝  ╚═╝ ║
# ║                                                                          ║
# ║   Tool      : OSubStorm — Subdomain & DNS Intelligence Harvester         ║
# ║   Category  : ORecon / OSINT / Passive Reconnaissance                   ║
# ║   Developer : khaled.s.haddad                                            ║
# ║   Website   : owlsec.org                                                 ║
# ║   Version   : v1.0                                                       ║
# ║   Year      : 2026                                                       ║
# ║                                                                          ║
# ║   Sources   : crt.sh · HackerTarget · BufferOver · AlienVault OTX       ║
# ║               ThreatCrowd · RapidDNS · URLScan.io · Archive.org         ║
# ║               Shodan (passive) · VirusTotal · SecurityTrails             ║
# ║                                                                          ║
# ║   Features  : DNS resolve · HTTP probe · Whois lookup                   ║
# ║               Export TXT / JSON / CSV / HTML · Rate-limit aware         ║
# ║               Multi-domain · Source selector · Session history           ║
# ║               Wildcard detection · Subdomain takeover hints              ║
# ║               Colored output · Progress bars · Auto-save option          ║
# ║                                                                          ║
# ╚══════════════════════════════════════════════════════════════════════════╝

from .entry_point import main_guard
