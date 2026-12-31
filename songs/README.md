# Song pages

One page per song that has a video, at `/songs/<slug>`.

- `songs.json`: title, album, video and credits for each song.
- `journal/<slug>.md`: David's entry, in his words only. First line `date: 31 December 2026`, then a blank line, then the text.
  Paragraphs, `## headings`, `*italics*`, `[links](https://…)` and `![alt](/picture.jpg)` work.
- `python3 songs/build.py` writes the pages into `public/songs/`. An empty entry leaves the journal part off the page.
- `python3 songs/build.py --private attention` writes the Attention page behind the password, with its video and still in `public/private/`.
- `python3 songs/build.py --preview DIR` writes the pages to DIR and marks where missing entries go.

A song with `"locked"` in `songs.json` has no public page; the other pages link to its password page and say "Coming soon".
To launch Attention: remove `locked`, move its video and still out of `public/private/`, and point the homepage card at `/songs/attention` without the "Coming soon" label.
`middleware.js` (repo root) puts everything under `/private/` behind a password.

The tree with Yael's line cut into it (`songs/quote-stills/`) is on the locked Attention page only. Once Yael agrees to be quoted and named in public:
copy both pictures to `public/`, set `SHOW_QUOTE` to `true` in `middleware.js` (the password page), and use `attention_still_quote.jpg` on the homepage card, with the line in its alt text and the "Coming soon" label moved to the bottom left, clear of the words. At launch, also set `quote_public` to `true` in `songs.json`.
