# -*- coding: utf-8 -*-
"""De samenvoegregel staat vast in CLAUDE.md (T-16933, zelfde grendel als sadat T-16549).

    python3 -m unittest test_samenvoegregel

Een cloudsessie draait geen hook en branch protection staat niet aan. Dus is de regel in CLAUDE.md de grendel
vooraf; deze test voorkomt dat hij stilletjes verdwijnt.
"""
import unittest
from pathlib import Path

CLAUDE = Path(__file__).resolve().parents[0] / "CLAUDE.md"


class Samenvoegregel(unittest.TestCase):
    def test_samenvoegregel_staat_in_claude_md(self):
        tekst = CLAUDE.read_text(encoding="utf-8")
        for woord in ("## Taaknummer en samenvoegpoort", "samenvoegpoort", "taaknummer", "cloudsessie",
                      "claude/", "in de werkstand", "werk/T-xxxx", "buiten de samenvoegpoort om"):
            self.assertIn(woord, tekst, f"CLAUDE.md mist '{woord}' in de samenvoegregel")


if __name__ == "__main__":
    unittest.main()
