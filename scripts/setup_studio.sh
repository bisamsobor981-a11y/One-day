#!/usr/bin/env bash
set -euo pipefail

# Repeatable, idempotent environment setup for One day Video Editing Studio.
sed -i '/case \$- in/,/esac/d' ~/.bashrc 2>/dev/null || true

APT_PACKAGES=(
  blender
  ffmpeg
  imagemagick
  sox
  libsox-fmt-all
  fonts-noto-core
  fonts-noto-ui-core
  fonts-lohit-deva
  fonts-sil-annapurna
  fonts-inter
  fonts-roboto
  fonts-montserrat
  fonts-lato
  fonts-open-sans
  fonts-bebas-neue
  libcairo2
)

MISSING_APT=()
for pkg in "${APT_PACKAGES[@]}"; do
  if ! dpkg -s "$pkg" >/dev/null 2>&1; then
    MISSING_APT+=("$pkg")
  fi
done

if [ ${#MISSING_APT[@]} -gt 0 ]; then
  sudo apt-get update -qq
  sudo DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends "${MISSING_APT[@]}"
  fc-cache -f
fi

if ! python3 -c "import PIL, cv2, numpy, pydub, matplotlib, cairosvg, scipy, faster_whisper, shapely, rembg" >/dev/null 2>&1; then
  python3 -m pip install --no-input --quiet pillow numpy opencv-python-headless pydub matplotlib cairosvg scipy faster-whisper shapely "rembg[cpu]"
fi

# Verify core toolchain and typography readiness
command -v blender >/dev/null
command -v ffmpeg >/dev/null
command -v ffprobe >/dev/null
command -v convert >/dev/null
command -v sox >/dev/null
python3 -c "import PIL, cv2, numpy, pydub, matplotlib, cairosvg, scipy, faster_whisper, shapely, rembg"
fc-match "Noto Sans Devanagari" | grep -qi "NotoSansDevanagari"
fc-match "Inter" | grep -qi "Inter"
fc-match "Bebas Neue" | grep -qi "BebasNeue"
echo "One day video editing studio environment ready."
