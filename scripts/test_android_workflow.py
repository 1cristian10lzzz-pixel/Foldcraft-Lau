#!/usr/bin/env python3
"""Contract checks for the Android APK workflow."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "android-plugin.yml"


class AndroidWorkflowContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = WORKFLOW.read_text(encoding="utf-8")

    def test_build_runs_for_pull_requests_to_main(self):
        self.assertIn("pull_request:", self.text)
        self.assertIn("branches: [main]", self.text)

    def test_debug_apk_is_signature_checked(self):
        self.assertIn('apksigner" verify --verbose "$DEBUG_APK"', self.text)

    def test_artifact_is_long_lived_and_contains_manifest(self):
        self.assertIn("retention-days: 30", self.text)
        self.assertIn("SHA256SUMS.txt", self.text)
        self.assertIn("BUILD_INFO.txt", self.text)
        self.assertIn("actions/upload-artifact@v4", self.text)

    def test_target_remains_arm64_minecraft_1122(self):
        self.assertIn("-Pmobilegl.abis=arm64-v8a", self.text)
        self.assertIn("Minecraft target: 1.12.2", self.text)
        self.assertIn("Forge target: 14.23.5.2864", self.text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
