# Yekke website

Static site for the band Yekke. Everything served lives in `public/`.

- `public/index.html` is the page. Copy is owned by the band's canon; change it there first.
- `build_assets.sh` rebuilds every image, the video and the mp3 in `public/` from the project's source files (`SRC=/mnt/project-files/yekke`).
- Vercel: import this repo at vercel.com/new. No framework, no build command; `vercel.json` points output at `public/`. Every push to `main` deploys.
