#!/usr/bin/env python3
"""Apply FoldCraft branding and the conservative Mali G52 baseline to MobileGL's plugin build."""
from pathlib import Path
import sys

if len(sys.argv) != 3:
    raise SystemExit("usage: prepare_mobilegl.py <app-build.gradle.kts> <strings.xml>")

gradle_path, strings_path = map(Path, sys.argv[1:])
gradle = gradle_path.read_text(encoding="utf-8")
strings = strings_path.read_text(encoding="utf-8")

replacements = {
    'displayName = "MobileGL"': 'displayName = "FoldCraft Renderer"',
    'rendererName = "MobileGL"': 'rendererName = "FoldCraft Renderer"',
    'manifestPlaceholders["appLabel"] = "MobileGL"': 'manifestPlaceholders["appLabel"] = "FoldCraft Renderer"',
    'customizable("MOBILEGL_FRAMES_IN_FLIGHT", "3",': 'customizable("MOBILEGL_FRAMES_IN_FLIGHT", "2",',
    'versionName = "%d.%02d-alpha.2".format(mobileGlVersionMajor, mobileGlVersionMinor)': 'versionName = "0.1.0-alpha"',
    'minMCVer = null,': 'minMCVer = "1.12.2",',
    'maxMCVer = null,': 'maxMCVer = "1.12.2",',
    'minMCVer = ""': 'minMCVer = "1.12.2"',
    'maxMCVer = ""': 'maxMCVer = "1.12.2"',
}
for old, new in replacements.items():
    count = gradle.count(old)
    expected = 2 if old == 'displayName = "MobileGL"' else 1
    if count != expected:
        raise SystemExit(f"expected {expected} occurrence(s) of {old!r}, found {count}; upstream changed, review patch")
    gradle = gradle.replace(old, new)

legacy_backend = 'put("MOBILEGL_BACKEND_TYPE", "DirectGLES")'
if gradle.count(legacy_backend) != 2:
    raise SystemExit("expected both legacy environment blocks; review upstream plugin changes")
gradle = gradle.replace(legacy_backend, legacy_backend + '\n                put("MOBILEGL_FRAMES_IN_FLIGHT", "2")', 2)

old_label = '<string name="app_name">MobileGL</string>'
if strings.count(old_label) != 1:
    raise SystemExit("upstream app_name changed; review branding patch")
strings = strings.replace(old_label, '<string name="app_name">FoldCraft Renderer</string>', 1)

gradle_path.write_text(gradle, encoding="utf-8")
strings_path.write_text(strings, encoding="utf-8")
print("Applied FoldCraft branding; restricted to Minecraft 1.12.2; DirectGLES default; frames in flight=2.")
