"""Where to find things. Override with environment variables."""
import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

# The PAMGuard checkout sits beside this repo by default: ~/workspaces/PAMGuard
PAMGUARD_HOME = Path(os.environ.get("PAMGUARD_HOME", REPO_ROOT.parent / "PAMGuard")).resolve()
