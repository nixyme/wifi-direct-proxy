"""Exercise language selection through the public CLI."""

import os
from pathlib import Path
import subprocess
import sys
import unittest

from messages import MESSAGES, language


class LanguageTests(unittest.TestCase):
    def test_locale_variants(self):
        for tag, code in {
            "zh_CN.UTF-8": "zh-CN",
            "zh-Hant-HK": "zh-TW",
            "zh_TW": "zh-TW",
            "pt_BR": "pt-BR",
            "ja_JP.UTF-8": "ja",
            "fr-CA": "fr",
            "C": "en",
            "sv_SE": "en",
        }.items():
            self.assertEqual(language(tag), code)

    def test_help(self):
        cli = Path(__file__).resolve().with_name("wifi.py")
        for code, strings in MESSAGES.items():
            with self.subTest(code=code):
                self.assertEqual(strings.keys(), MESSAGES["en"].keys())
                for args in (["--lang", code], ["install", "--lang", code]):
                    output = subprocess.check_output(
                        [sys.executable, "-B", str(cli), *args, "--help"],
                        env={**os.environ, "PYTHONIOENCODING": "utf-8", "LC_ALL": "C"},
                        encoding="utf-8",
                        timeout=10,
                    )
                    self.assertIn(strings["install"], output)
