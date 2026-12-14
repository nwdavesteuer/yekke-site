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
s=s.replace('src="its_fear_band.mp4"','src="/its_fear_fullsong.mp4"').replace('poster="band_poster.jpg"','poster="/its_fear_poster.jpg"')
s=re.sub(r'(src|href)="([a-z_0-9]+\.jpg)"',r'\1="/inside/\2"',s)
s=re.sub(r"img:'([a-z_0-9]+\.jpg)'",r"img:'/inside/\1'",s)
s=re.sub(r"(['\"])(era_[a-z0-9]+\.jpg|vis_[a-z_]+\.jpg)\1",r"\1/inside/\2\1",s)
open(sys.argv[2],'w').write(s)
PY
rm -f "$D"/*.jpg
for f in $(grep -oE "/inside/[a-z_0-9]+\.jpg" "$D/index.html" | sort -u | sed 's#/inside/##'); do cp "$S/$f" "$D/"; done
grep -q 'noindex' "$D/index.html" || { echo "noindex missing" >&2; exit 1; }
ls "$D"
# Long Wall work-in-progress clip, unless the source already has it
python3 -I - "$D/index.html" <<'PY'
import sys
p=sys.argv[1];s=open(p).read()
if 'longwall_s1.mp4' not in s:
    a='<h3 class="vh">Shape-shifting</h3>'
    assert a in s, 'anchor missing'
    clip='''<figure class="wipvid"><video src="/longwall_s1.mp4?v=2" poster="/longwall_s1.jpg?v=2" controls preload="none" playsinline></video><figcaption>It’s Fear, the first 50 seconds of the video in progress.</figcaption></figure>
    '''
    s=s.replace(a,clip+a,1)
    s=s.replace('</style>','.wipvid{margin:26px 0 30px}.wipvid figcaption{font-size:14px;margin-top:8px;color:var(--mute)}\n</style>',1)
    open(p,'w').write(s)
PY
