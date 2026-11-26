#!/usr/bin/env python3
"""Inject XFox Player permissions into the Capacitor-generated AndroidManifest.

Run after `npx cap add android`, before `npx cap sync` / build:
    python3 scripts/apply-android-manifest.py

Idempotent: permissions already present are not duplicated.
Only touches android/app/src/main/AndroidManifest.xml.
Does NOT request MANAGE_EXTERNAL_STORAGE (broad storage) — XFox uses the
system file picker (SAF), see android-permissions.md.
"""
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

MANIFEST = Path("android/app/src/main/AndroidManifest.xml")
ANDROID_NS = "http://schemas.android.com/apk/res/android"
ET.register_namespace("android", ANDROID_NS)

# (name, extra attributes)
PERMISSIONS = [
    ("android.permission.READ_MEDIA_VIDEO", {}),
    ("android.permission.READ_MEDIA_AUDIO", {}),
    ("android.permission.READ_EXTERNAL_STORAGE", {"android:maxSdkVersion": "32"}),
    ("android.permission.FOREGROUND_SERVICE", {}),
    ("android.permission.FOREGROUND_SERVICE_MEDIA_PLAYBACK", {}),
    ("android.permission.POST_NOTIFICATIONS", {}),
    ("android.permission.WAKE_LOCK", {}),
    ("android.permission.MODIFY_AUDIO_SETTINGS", {}),
    ("android.permission.BLUETOOTH_CONNECT", {}),
    ("android.permission.INTERNET", {}),
    ("android.permission.ACCESS_NETWORK_STATE", {}),
]


def main() -> int:
    if not MANIFEST.exists():
        print(f"ERROR: {MANIFEST} not found — run `npx cap add android` first.", file=sys.stderr)
        return 1
    tree = ET.parse(MANIFEST)
    root = tree.getroot()
    existing = {
        el.get(f"{{{ANDROID_NS}}}name")
        for el in root.findall("uses-permission")
    }
    added = []
    for name, attrs in PERMISSIONS:
        if name in existing:
            continue
        el = ET.SubElement(root, "uses-permission")
        el.set(f"{{{ANDROID_NS}}}name", name)
        for k, v in attrs.items():
            el.set(k, v)
        added.append(name)
    # Mark the playback foreground service type on the service element if present.
    for svc in root.iter("service"):
        if "MediaPlayback" in (svc.get(f"{{{ANDROID_NS}}}name") or ""):
            svc.set(f"{{{ANDROID_NS}}}foregroundServiceType", "mediaPlayback")
    tree.write(MANIFEST, encoding="utf-8", xml_declaration=True)
    print(f"AndroidManifest updated: +{len(added)} permission(s): {', '.join(added) or 'none (already present)'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
