"""Offline checks for the public timeline. Run with python3 -m unittest test_timeline_data."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).parent
HTML = (ROOT / "index.html").read_text()
ERAS = {
    name: json.loads((ROOT / name).read_text())
    for name in re.findall(r"file: '([^']+\.json)'", HTML)
}
EVENTS = [event for era in ERAS.values() for event in era]


class TimelineTests(unittest.TestCase):
    def test_event_links(self):
        ids = {str(event["id"]) for event in EVENTS}
        self.assertEqual(len(ERAS), 6)
        self.assertEqual(len(ids), len(EVENTS))
        threads = HTML.split("const threads = [")[1].split("].map(line")[0]
        links = set()
        for row in threads.strip().splitlines():
            thread = row.strip().rstrip(",")[1:-1].split()
            self.assertGreater(len(thread), 1)
            links.update(thread)
        self.assertEqual(links, ids)

    def test_accounts(self):
        for event in EVENTS:
            with self.subTest(event=event["id"]):
                self.assertIn(event["account"], {
                    "Recorded history", "Disputed account", "Religious tradition", "Folklore"
                })
                self.assertTrue(event["sources"])
                self.assertTrue(all(source.strip() for source in event["sources"]))
                subs = event.get("sub_events", [])
                self.assertEqual(len(subs), len({sub["id"] for sub in subs}))

    def test_date_order(self):
        for name, era in ERAS.items():
            if "position" in era[0]:
                for event in era:
                    for coordinate in ("top", "left"):
                        self.assertRegex(event["position"][coordinate], r"^\d+(\.\d+)?%$")
                continue
            with self.subTest(era=name):
                self.assertEqual(len(era), len({e["order_id"] for e in era}))
                years = []
                for event in sorted(era, key=lambda e: e["order_id"]):
                    match = re.search(r"(-?[\d,]+) BEC", event["date"])
                    if match:
                        years.append(int(match[1].replace(",", "")))
                self.assertEqual(years, sorted(years))
