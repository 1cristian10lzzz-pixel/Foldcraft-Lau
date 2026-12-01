#!/usr/bin/env python3
"""Regression tests for the pinned MobileGL plugin patch."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
PATCH = ROOT / "scripts" / "prepare_mobilegl.py"

class PrepareMobileGLTests(unittest.TestCase):
    def run_patch(self, gradle_text, strings_text):
        with tempfile.TemporaryDirectory() as tmp:
            gradle = Path(tmp) / "build.gradle.kts"
            strings = Path(tmp) / "strings.xml"
            gradle.write_text(gradle_text, encoding="utf-8")
            strings.write_text(strings_text, encoding="utf-8")
            result = subprocess.run([sys.executable, str(PATCH), str(gradle), str(strings)], text=True, capture_output=True)
            return result, gradle.read_text(encoding="utf-8"), strings.read_text(encoding="utf-8")

    def fixture(self):
        gradle = "\n".join([
            'displayName = "MobileGL"',
            'displayName = "MobileGL"',
            'rendererName = "MobileGL"',
            'manifestPlaceholders["appLabel"] = "MobileGL"',
            'customizable("MOBILEGL_FRAMES_IN_FLIGHT", "3",',
            'versionName = "%d.%02d-alpha.2".format(mobileGlVersionMajor, mobileGlVersionMinor)',
            'minMCVer = null,',
            'maxMCVer = null,',
            'minMCVer = ""',
            'maxMCVer = ""',
            'put("MOBILEGL_BACKEND_TYPE", "DirectGLES")',
            'put("MOBILEGL_BACKEND_TYPE", "DirectGLES")',
        ])
        return gradle, '<resources><string name="app_name">MobileGL</string></resources>'

    def test_applies_branding_version_scope_and_safe_defaults(self):
        gradle, strings = self.fixture()
        result, out_gradle, out_strings = self.run_patch(gradle, strings)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(out_gradle.count('displayName = "FoldCraft Renderer"'), 2)
        self.assertIn('rendererName = "FoldCraft Renderer"', out_gradle)
        self.assertIn('versionName = "0.1.0-alpha"', out_gradle)
        self.assertEqual(out_gradle.count('minMCVer = "1.12.2"'), 2)
        self.assertEqual(out_gradle.count('maxMCVer = "1.12.2"'), 2)
        self.assertEqual(out_gradle.count('put("MOBILEGL_FRAMES_IN_FLIGHT", "2")'), 2)
        self.assertIn('customizable("MOBILEGL_FRAMES_IN_FLIGHT", "2",', out_gradle)
        self.assertIn('<string name="app_name">FoldCraft Renderer</string>', out_strings)

    def test_ci_builds_low_latency_monolith_for_minecraft_1122(self):
        workflow = (ROOT / ".github" / "workflows" / "android-plugin.yml").read_text(encoding="utf-8")
        self.assertEqual(workflow.count("-Pmobilegl.buildDisaggregated=OFF"), 2)
        self.assertEqual(workflow.count("-Pmobilegl.buildDisaggregatedInproc=OFF"), 2)
        self.assertNotIn("-Pmobilegl.buildDisaggregated=ON", workflow)
        self.assertNotIn("-Pmobilegl.buildDisaggregatedInproc=ON", workflow)

    def test_fails_closed_when_upstream_anchor_changes(self):
        gradle, strings = self.fixture()
        gradle = gradle.replace('rendererName = "MobileGL"', 'rendererName = "ChangedUpstream"')
        result, _, _ = self.run_patch(gradle, strings)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("upstream changed", result.stderr)

if __name__ == "__main__":
    unittest.main(verbosity=2)