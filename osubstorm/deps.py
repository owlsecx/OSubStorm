import argparse
import atexit
import html
import io
import os
import sys
import re
import csv
import json
import time
import socket
import signal
import platform
import queue
import secrets
import struct
import threading
import concurrent.futures
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit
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
