"""Cache the total citation count from the public Google Scholar badge endpoint."""
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen

PROFILE = "_MAKSLkAAAAJ"
URL = f"https://google-scholar-badge.vercel.app/citations?user={PROFILE}"


def citations(badge):
    if badge.get("label") != "Citations" or badge.get("namedLogo") != "Google Scholar":
        raise ValueError("Unexpected Scholar badge")
    value = str(badge.get("message", "")).replace(",", "")
    if not value.isdecimal() or not 4000 <= int(value) < 100_000_000:
        raise ValueError("Unexpected citation count")
    return int(value)


if __name__ == "__main__":
    with urlopen(URL, timeout=30) as response:
        total = citations(json.load(response))
    data = {"profile": PROFILE, "citations": total, "updated": datetime.now(timezone.utc).date().isoformat()}
    Path("scholar.json").write_text(json.dumps(data) + "\n")
    print(data)
