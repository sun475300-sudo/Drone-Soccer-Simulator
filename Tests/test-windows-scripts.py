"""Checks for the PowerShell scripts that need neither Windows nor an Unreal build."""
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRACKED = subprocess.check_output(
    ["git", "-c", "core.quotepath=off", "ls-files"], cwd=ROOT, text=True, encoding="utf-8"
).splitlines()
SCRIPTS = {name: (ROOT / name).read_bytes() for name in TRACKED if name.endswith(".ps1")}


class WindowsScriptTests(unittest.TestCase):
    def test_scripts_with_korean_text_have_a_bom(self):
        # Windows PowerShell 5.1 reads a file without a BOM in the PC's own code page.
        self.assertEqual([name for name, data in SCRIPTS.items()
                          if not data.isascii() and not data.startswith(b"\xef\xbb\xbf")], [])

    def test_scripts_do_not_reuse_the_automatic_input_variable(self):
        # Any use of $input makes "powershell -File" wait for the end of standard input.
        self.assertEqual([name for name, data in SCRIPTS.items() if re.search(rb"\$input\b", data, re.I)], [])

    def test_source_zip_includes_every_tracked_folder(self):
        folders = re.search(rb"\$sourceFolders = @\((.*?)\)", SCRIPTS["Tests/package-source.ps1"]).group(1).decode()
        self.assertEqual({name.split("/")[0] for name in TRACKED if "/" in name} - set(re.findall("'(.+?)'", folders)), set())


if __name__ == "__main__":
    unittest.main(verbosity=2)
