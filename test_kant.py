"""Rooktest per kant: controleert de CLI-vlaggen zonder login en zonder netwerk.

    python test_kant.py          # nep-CLI, draait overal
    python test_kant.py echt     # roept de echte claude aan (vraagt een login)
    python test_kant.py echt codex
"""
import shutil
import sys
from unittest import mock

import debat

systeem = debat.HUISREGELS.format(max_woorden=60)
prompt = "ONDERWERP\nIs koffie beter dan thee?\n\nJOUW POSITIE\nJij verdedigt koffie.\n\nOpen het debat. Maximaal 60 woorden."


def test_claude_vlaggen():
    opgenomen = {}

    def nep_draai(cmd, invoer, *a, **k):
        opgenomen["cmd"] = cmd
        opgenomen["invoer"] = invoer
        return 0, "koffie wint\n", ""

    with mock.patch.object(debat, "_draai", nep_draai), \
            mock.patch.object(shutil, "which", lambda naam: "/nep/" + naam):
        uit = debat.roep_claude(systeem, prompt, "sonnet", 180)
    cmd = opgenomen["cmd"]
    assert uit == "koffie wint"
    assert cmd[0] == "/nep/claude" and "-p" in cmd
    assert "--safe-mode" in cmd and "--no-session-persistence" in cmd
    assert cmd[cmd.index("--tools") + 1] == ""
    assert cmd[cmd.index("--model") + 1] == "sonnet"
    assert cmd[cmd.index("--system-prompt") + 1] == systeem
    assert opgenomen["invoer"] == prompt


def test_claude_fout_wordt_gemeld():
    with mock.patch.object(debat, "_draai", lambda *a, **k: (1, "", "Not logged in")), \
            mock.patch.object(shutil, "which", lambda naam: "/nep/" + naam):
        try:
            debat.roep_claude(systeem, prompt, "sonnet", 180)
        except RuntimeError as e:
            assert "exitcode 1" in str(e) and "Not logged in" in str(e)
        else:
            raise AssertionError("RuntimeError verwacht bij exitcode 1")


def test_codex_vlaggen():
    opgenomen = {}

    def nep_draai(cmd, invoer, *a, **k):
        opgenomen["cmd"] = cmd
        return 0, "koffie wint\n", ""

    with mock.patch.object(debat, "_draai", nep_draai), \
            mock.patch.object(shutil, "which", lambda naam: "/nep/" + naam):
        debat.roep_codex(systeem, prompt, "", 180)
    cmd = opgenomen["cmd"]
    assert cmd[0] == "/nep/codex" and "exec" in cmd
    assert cmd[cmd.index("--sandbox") + 1] == "read-only"
    assert "--ephemeral" in cmd and cmd[-1] == "-"


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "echt":
        if len(sys.argv) > 2 and sys.argv[2] == "codex":
            print(debat.roep_codex(systeem, prompt, "", 180))
        else:
            print(debat.roep_claude(systeem, prompt, "sonnet", 180))
    else:
        for f in (test_claude_vlaggen, test_claude_fout_wordt_gemeld, test_codex_vlaggen):
            f()
            print("ok", f.__name__)
