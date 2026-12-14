#!/usr/bin/env bash
# Rebuild the site's media from the project files. Run before each deploy.
set -euo pipefail
SRC=${SRC:-/mnt/project-files/yekke}
OUT=${OUT:-$(dirname "$0")/public}
mkdir -p "$OUT"
img(){ python3 -I -c "import sys;from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB');w=int(sys.argv[3]);im.thumbnail((w,w*2));im.save(sys.argv[2],quality=84,optimize=True,progressive=True)" "$1" "$2" "$3"; }
img "$SRC/glasses/b2_lineup_rimless_blue.jpg" "$OUT/hero.jpg" 1400
img "$SRC/joiner/b2_title_stencil.jpg"   "$OUT/cover.jpg" 1200
img "$SRC/joiner/b2_title_stencil.jpg"   "$OUT/og.jpg" 1200
for m in andrea opa; do img "$SRC/profiles/${m}_profile_v2.jpg" "$OUT/$m.jpg" 720; done
img "$SRC/profiles/andreas_profile_v3.jpg" "$OUT/andreas.jpg" 720
img "$SRC/profiles/david_profile_v3.jpg" "$OUT/david.jpg" 720
img "$SRC/profiles/stein_profile_v2.jpg" "$OUT/stein.jpg" 600
ffmpeg -v error -y -i "$SRC/video/longwall/its_fear_full_v1.mp4" -vf scale=-2:720 -c:v libx264 -preset medium -crf 26 -maxrate 1200k -bufsize 2400k -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart "$OUT/its_fear_fullsong.mp4"
python3 -I -c "import sys;from PIL import Image;im=Image.open(sys.argv[1]).convert('RGB');im.thumbnail((1280,1280));im.save(sys.argv[2],quality=84)" "$SRC/video/longwall/its_fear_full_v1_poster.jpg" "$OUT/its_fear_poster.jpg"
ffmpeg -v error -y -i "$SRC/video/its_fear_canvas_9x16_v2.mp4" -an -vf scale=360:-2 -c:v libx264 -preset slow -crf 27 -pix_fmt yuv420p -movflags +faststart "$OUT/canvas_loop.mp4"
python3 -I -c "import sys;from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB');im=im.crop((0,0,min(im.size),min(im.size))).resize((180,180));im.save(sys.argv[2])" "$SRC/profiles/opa_profile_v2.jpg" "$OUT/apple-touch-icon.png"
ls -la "$OUT"
