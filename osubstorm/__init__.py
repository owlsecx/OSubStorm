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
# ║   Version   : 2.0.0                                                       ║
# ║   Year      : 2026                                                       ║
# ║                                                                          ║
# ║   Sources   : crt.sh · Cert Spotter · HackerTarget · RapidDNS            ║
# ║               URLScan.io · Anubis · Archive.org · Common Crawl           ║
# ║               with a key: OTX · Shodan · VirusTotal · SecurityTrails     ║
# ║                                                                          ║
# ║   Features  : DNS resolve · HTTP probe · Whois lookup                   ║
# ║               Export TXT / JSON / CSV / HTML · Rate-limit aware         ║
# ║               Multi-domain · Source selector · Session history           ║
# ║               Wildcard detection · Subdomain takeover hints              ║
# ║               Colored output · Progress bars · Comparison                ║
# ║                                                                          ║
# ╚══════════════════════════════════════════════════════════════════════════╝

from .entry_point import main_guard
