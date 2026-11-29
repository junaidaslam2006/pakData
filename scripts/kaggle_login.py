"""Save your Kaggle API token where the Kaggle CLI looks for it (~/.kaggle/access_token).

Run:  python scripts/kaggle_login.py
Then paste the token from kaggle.com/settings -> API -> "Generate New Token".
The token is read without echoing and is never printed.
"""

import getpass
from pathlib import Path

token = getpass.getpass("Paste your Kaggle API token (hidden) and press Enter: ").strip()
if len(token) < 20:
    raise SystemExit("That doesn't look like a full token. Nothing was saved; run this again.")
d = Path.home() / ".kaggle"
d.mkdir(exist_ok=True)
(d / "access_token").write_text(token, encoding="utf-8")
print(f"Saved. Kaggle token stored in {d / 'access_token'} ({len(token)} characters).")
