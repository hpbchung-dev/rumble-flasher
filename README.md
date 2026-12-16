# Rumble web flasher

https://hpbchung-dev.github.io/rumble-flasher/ — flash Rumble (ESP32-S3) firmware from Chrome / Edge.

The page lists every version in `firmware/versions.json`. It preselects the
release marked **Latest** on GitHub (or the highest version if GitHub can't be
reached). `?version=1.1.1` links to a specific version.

## Add a version

```bash
python3 scripts/add_version.py 1.1.3 /path/to/rumble-v1.1.3-merged.bin
git add -A && git commit -m "Rumble web flasher v1.1.3" && git push
gh release create v1.1.3 firmware/v1.1.3/rumble-v1.1.3-merged.bin --title "Rumble v1.1.3" --notes "..."
```

The script copies the image to `firmware/v<ver>/`, writes its manifest,
regenerates `firmware/versions.json` and points the root `manifest.json` at the
newest version. Release notes on GitHub are shown on the page. Images must live
in this repo: GitHub release downloads can't be fetched by the browser (no CORS).
