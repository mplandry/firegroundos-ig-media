#!/usr/bin/env bash
# One-time per session: fonts + python deps for the FiregroundOS IG kit. Run from the kit folder.
set -e
KIT="$(cd "$(dirname "$0")" && pwd)"; mkdir -p "$KIT/fonts"; T=$(mktemp -d); cd "$T"
npm pack @fontsource/barlow-condensed @fontsource/inter @fontsource/jetbrains-mono >/dev/null 2>&1
for f in *.tgz; do mkdir -p x && tar xzf "$f" -C x && mv x/package "${f%.tgz}"; done
cp fontsource-barlow-condensed-*/files/barlow-condensed-latin-{600,700,800}-normal.woff2 \
   fontsource-inter-*/files/inter-latin-{400,600,800}-normal.woff2 \
   fontsource-jetbrains-mono-*/files/jetbrains-mono-latin-{500,700}-normal.woff2 "$KIT/fonts/"
python3 -c "import playwright, PIL" 2>/dev/null || pip install --break-system-packages -q playwright pillow
test -x /usr/bin/google-chrome || python3 -m playwright install chromium
which ffmpeg >/dev/null || (apt-get install -y ffmpeg >/dev/null 2>&1 || pip install --break-system-packages -q imageio-ffmpeg)
echo "kit ready: $(ls "$KIT/fonts" | wc -l) fonts"
