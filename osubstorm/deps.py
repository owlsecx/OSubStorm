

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

import os
import sys
import re
import csv
import json
import time
import socket
import signal
import hashlib
import platform
import tempfile
import threading
import ipaddress
import concurrent.futures
from copy import deepcopy
from datetime import datetime
from typing import Any, Dict, List, Optional, Set, Tuple

# ─── DEPENDENCY CHECK ─────────────────────────────────────────────────────────
try:
    import requests
    from urllib3.exceptions import InsecureRequestWarning
    requests.packages.urllib3.disable_warnings(InsecureRequestWarning)
    REQUESTS_OK = True
except ImportError:
    REQUESTS_OK = False
    requests = None
