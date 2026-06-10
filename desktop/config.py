"""
App-wide settings for the SendBlaster desktop app.

SERVER_URL is where the server "brain" lives:
  • Running from source (development) → local server on port 8001.
  • Running as the packaged/installed app → the production server.
You can always override either with the SENDBLASTER_SERVER_URL environment variable.
"""

import os
import sys

PRODUCTION_URL = "https://app.nebs-it.com"
DEVELOPMENT_URL = "http://127.0.0.1:8001"

# A PyInstaller-built app sets sys.frozen — use the production server then.
_default = PRODUCTION_URL if getattr(sys, "frozen", False) else DEVELOPMENT_URL

SERVER_URL = os.environ.get("SENDBLASTER_SERVER_URL", _default)
