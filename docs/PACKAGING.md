# TECMS — Packaging the Desktop App

The desktop app is bundled with **PyInstaller** into a standalone app that
team members run without installing Python. It auto-targets the production
server (`https://app.nebs-it.com`) when run as a built app, and `localhost`
when run from source (see `desktop/config.py`).

## Build config
- `desktop/TECMS.spec` — the PyInstaller recipe (one folder per OS; a `.app`
  bundle on macOS). Same spec on every platform.

## Building one platform locally
PyInstaller only builds for the OS it runs on. From `desktop/`:
```bash
pip install -r requirements.txt pyinstaller
pyinstaller --noconfirm TECMS.spec
# result: dist/TECMS/  (and dist/TECMS.app on macOS)
```

## Building all three (recommended): GitHub Actions
`.github/workflows/build-desktop.yml` builds **Windows, Linux and macOS** on
GitHub's runners and uploads each as a downloadable artifact.

1. Push this repository to GitHub (one-time).
2. Either push a version tag — `git tag v1.0 && git push --tags` — or open the
   **Actions** tab → "Build desktop installers" → **Run workflow**.
3. When it finishes, download the artifacts: **TECMS-Windows**,
   **TECMS-Linux**, **TECMS-macOS**.

## Giving it to the team
- **Windows:** unzip `TECMS-Windows`, run `TECMS\TECMS.exe`.
- **Linux:** unzip `TECMS-Linux`, run `TECMS/TECMS`.
- **macOS:** open `TECMS.app`.

(First launch may warn about an unknown developer — that's normal for an
unsigned app. Code-signing/notarization can be added later if wanted.)

## Updating
Rebuild after changes (new tag or re-run the workflow) and redistribute.
