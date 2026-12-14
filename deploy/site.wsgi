import os
import site
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1] / "rostok"
venv = root / ".venv"
site.addsitedir(str(venv / "lib" / f"python{sys.version_info.major}.{sys.version_info.minor}" / "site-packages"))
sys.path.insert(0, str(root))
from config.wsgi import application
