"""Save the all-time citations from Xiao Yang's public Google Scholar profile."""
import json
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import urlopen

PROFILE = "_MAKSLkAAAAJ"


class Metrics(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_table = self.in_cell = False
        self.cells = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "table" and attrs.get("id") == "gsc_rsb_st":
            self.in_table = True
        if self.in_table and tag == "td" and "gsc_rsb_std" in attrs.get("class", "").split():
            self.in_cell = True
            self.cells.append("")

    def handle_data(self, text):
        if self.in_cell:
            self.cells[-1] += text

    def handle_endtag(self, tag):
        if tag == "td":
            self.in_cell = False
        elif tag == "table":
            self.in_table = False


def citations(html):
    metrics = Metrics()
    metrics.feed(html)
    if PROFILE not in html or len(metrics.cells) < 6:
        raise ValueError("Missing Scholar profile or metrics table")
    total, recent = [int(value.replace(",", "")) for value in metrics.cells[:2]]
    if not 0 <= recent <= total or total < 4000:
        raise ValueError("Unexpected Scholar counts")
    return total


if __name__ == "__main__":
    with urlopen(f"https://scholar.google.com/citations?user={PROFILE}&hl=en", timeout=25) as page:
        total = citations(page.read().decode("utf-8"))
    data = {"profile": PROFILE, "citations": total, "updated": datetime.now(timezone.utc).date().isoformat()}
    Path("scholar.json").write_text(json.dumps(data) + "\n")
    print(data)
