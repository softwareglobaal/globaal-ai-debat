# -*- coding: utf-8 -*-
"""Publieke repo: nooit een eigen runner (T-18932). Een vreemde PR zou anders code op onze machine draaien.

    python3 -m unittest test_geen_eigen_runner
"""
import re
import unittest
from pathlib import Path

WERKSTROMEN = Path(__file__).resolve().parent / ".github" / "workflows"


class GeenEigenRunner(unittest.TestCase):
    def test_geen_self_hosted_in_werkstromen(self):
        bestanden = sorted(WERKSTROMEN.glob("*.y*ml"))
        self.assertTrue(bestanden, "geen werkstromen gevonden")
        for b in bestanden:
            tekst = re.sub(r"(?m)^\s*#.*$", "", b.read_text(encoding="utf-8"))
            self.assertNotIn("self-hosted", tekst, f"{b.name}: self-hosted runner in een publieke repo")
            self.assertNotIn("linux-pc", tekst, f"{b.name}: eigen testmachine in een publieke repo")

    def test_grendels_heeft_time_out_en_annuleert(self):
        tekst = (WERKSTROMEN / "grendels.yml").read_text(encoding="utf-8")
        self.assertIn("timeout-minutes:", tekst)
        self.assertIn("cancel-in-progress: true", tekst)


if __name__ == "__main__":
    unittest.main()
