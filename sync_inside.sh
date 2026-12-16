#!/usr/bin/env bash
# Copy the Inside Yekke page from the project files into public/inside/, pointing media at the site's shared files.
set -euo pipefail
S=${S:-/mnt/project-files/yekke/inside}
D=$(dirname "$0")/public/inside
mkdir -p "$D"
python3 -I - "$S/index.html" "$D/index.html" <<'PY'
import re,sys
s=open(sys.argv[1]).read()
s=re.sub(r'<meta name="claude:search"[^>]*>\n?','',s)
s=s.replace('src="its_fear_band.mp4"','src="/its_fear_fullsong.mp4?v=lw4"').replace('poster="band_poster.jpg"','poster="/its_fear_poster.jpg?v=lw1"').replace('src="maslow.mp4"','src="/maslow.mp4?v=m1"').replace('poster="maslow_poster.jpg"','poster="/maslow_poster.jpg?v=m1"')
s=re.sub(r'(src|href)="([a-z_0-9]+\.jpg)"',r'\1="/inside/\2"',s)
s=re.sub(r'src="([a-z_0-9]+\.mp3)"',r'src="/inside/\1"',s)
s=re.sub(r"img:'([a-z_0-9]+\.jpg)'",r"img:'/inside/\1'",s)
s=re.sub(r"(['\"])(era_[a-z0-9]+\.jpg|vis_[a-z_]+\.jpg)\1",r"\1/inside/\2\1",s)
open(sys.argv[2],'w').write(s)
PY
rm -f "$D"/*.jpg "$D"/*.mp3
for f in $(grep -oE "/inside/[a-z_0-9]+\.mp3" "$D/index.html" | sort -u | sed 's#/inside/##'); do cp "$S/$f" "$D/"; done
for f in $(grep -oE "/inside/[a-z_0-9]+\.jpg" "$D/index.html" | sort -u | sed 's#/inside/##'); do cp "$S/$f" "$D/"; done
grep -q 'noindex' "$D/index.html" || { echo "noindex missing" >&2; exit 1; }
ls "$D"
# Member portraits come from the main page build, so both pages match
for m in david andrea andreas opa; do [ -f "$D/$m.jpg" ] && cp "$(dirname "$0")/public/$m.jpg" "$D/$m.jpg"; done
# The lineup: hero from the main build, era_home at 720 from the lineup master
[ -f "$D/hero.jpg" ] && cp "$(dirname "$0")/public/hero.jpg" "$D/hero.jpg"
[ -f "$D/era_home.jpg" ] && python3 -I -c "import sys;from PIL import Image;im=Image.open(sys.argv[1]).convert('RGB');im.thumbnail((720,720));im.save(sys.argv[2],quality=84,optimize=True,progressive=True)" /mnt/project-files/yekke/lineup/b2_lineup_v5.jpg "$D/era_home.jpg"
# Era panels from the fitted masters (David's new look)
for f in "$D"/era_[0-9]*.jpg; do [ -f "$f" ] || continue; y=$(basename "$f" .jpg | sed 's/era_//'); m=/mnt/project-files/yekke/eras/fit/era_${y}_fit.png; [ -f "$m" ] && python3 -I -c "import sys;from PIL import Image;im=Image.open(sys.argv[1]).convert('RGB');im.thumbnail((720,720));im.save(sys.argv[2],quality=84,optimize=True,progressive=True)" "$m" "$f"; done
# Inside cover = main build cover
[ -f "$D/cover.jpg" ] && cp "$(dirname "$0")/public/cover.jpg" "$D/cover.jpg"
# Cache-bust every /inside image by content hash
python3 -I - "$D" <<'PY'
import sys,re,hashlib,os
d=sys.argv[1];p=os.path.join(d,'index.html');s=open(p).read()
def f(m):
    n=m.group(1);h=hashlib.md5(open(os.path.join(d,n),'rb').read()).hexdigest()[:8]
    return '/inside/'+n+'?v='+h
s=re.sub(r'/inside/([a-z_0-9]+\.jpg)(\?v=[0-9a-f]+)?',f,s)
open(p,'w').write(s)
PY
