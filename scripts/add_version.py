#!/usr/bin/env python3
"""Add a firmware version to the web flasher.

    python3 scripts/add_version.py 1.1.3 /path/to/rumble-merged.bin

Copies the merged image to firmware/v<ver>/, writes its esp-web-tools
manifest, regenerates firmware/versions.json (newest first) and points the
root manifest.json at the newest version. Then commit, push, and publish a
GitHub release tagged v<ver>: the page preselects the release marked
"Latest" on GitHub (falling back to the highest version in versions.json).
"""
import datetime
import json
import pathlib
import re
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FW = ROOT / "firmware"
CHIP = "ESP32-S3"


def semver_key(v):
    return tuple(int(x) for x in re.findall(r"\d+", v)[:3])


def manifest(version, path):
    return {
        "name": "Rumble",
        "version": version,
        "new_install_prompt_erase": True,
        "builds": [{"chipFamily": CHIP, "parts": [{"path": path, "offset": 0}]}],
    }


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n")


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    version = sys.argv[1].lstrip("v")
    src = pathlib.Path(sys.argv[2])
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        sys.exit(f"bad version: {version} (want X.Y.Z)")
    if not src.is_file():
        sys.exit(f"no such file: {src}")

    bin_name = f"rumble-v{version}-merged.bin"
    vdir = FW / f"v{version}"
    vdir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, vdir / bin_name)
    write_json(vdir / "manifest.json", manifest(version, bin_name))

    index_path = FW / "versions.json"
    old = {}
    if index_path.exists():
        old = {e["version"]: e for e in json.loads(index_path.read_text())["versions"]}
    today = datetime.date.today().isoformat()

    entries = []
    for d in FW.glob("v*/manifest.json"):
        v = json.loads(d.read_text())["version"]
        e = old.get(v, {"version": v, "date": today})
        if v == version:
            e["date"] = today
        e["manifest"] = f"firmware/v{v}/manifest.json"
        e["bin"] = f"firmware/v{v}/rumble-v{v}-merged.bin"
        entries.append(e)
    entries.sort(key=lambda e: semver_key(e["version"]), reverse=True)
    write_json(index_path, {"versions": entries})

    newest = entries[0]["version"]
    write_json(ROOT / "manifest.json",
               manifest(newest, f"firmware/v{newest}/rumble-v{newest}-merged.bin"))
    print(f"added v{version}; newest is v{newest}; {len(entries)} versions listed")


if __name__ == "__main__":
    main()
