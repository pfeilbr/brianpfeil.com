# brianpfeil.com

Personal site built with [Hugo](https://gohugo.io/), in nine languages:
English at the root, and `zh es pt fr de it ja ko` under `/<code>/`. Posts are
English-only; pages, layouts and UI strings are translated.

For working on it with an AI agent, `CLAUDE.md` holds the conventions and the
gotchas that have bitten before, and opens with where current work stands.

## Prerequisites

- [Hugo Extended](https://gohugo.io/installation/) **0.166.0** — the version
  CI is pinned to. A different local version can build fine and still fail to
  deploy.
- [Go](https://go.dev/) 1.25+ — only for generating posts from GitHub repos
- Python 3.11+ and [ffmpeg](https://ffmpeg.org/) — only for the media page
- [Terraform](https://www.terraform.io/) 1.10+ and the AWS CLI — only for
  `infra/`

## Quick start

    make dev       # dev server at http://localhost:1313
    make verify    # every test suite, then a checked production build

## Project structure

    .
    ├── content/
    │   ├── post/              # posts (manual + generated-*.md)
    │   ├── projects/          # project bundles
    │   └── *.md, *.<lang>.md  # standalone pages, one file per language
    ├── data/                  # structure behind data-driven pages (music, media, …)
    ├── i18n/                  # UI strings — every key in all nine files
    ├── layouts/               # all templates in-repo, no theme
    ├── assets/
    │   ├── css/main.css       # hand-written utility CSS (not Tailwind)
    │   └── js/search.js       # client-side search
    ├── static/                # images and other files served as-is
    ├── tools/
    │   ├── generate-posts/    # Go: posts from GitHub repo READMEs
    │   ├── instagram-media/   # Python: /media/ from an Instagram export
    │   ├── i18n-check/        # Python: the nine languages agree; no English fallback
    │   └── link-check/        # Python: posts whose repo link a visitor can't open
    ├── infra/                 # Terraform for the AWS side (see infra/README.md)
    ├── config.yaml            # Hugo config, including per-language menus
    └── Makefile

## Writing a new post

### Manual post

    hugo new post/my-new-post-title/index.md

Edit the file, then run `make dev` to preview.

### Generated posts (from GitHub repos)

`tools/generate-posts/` creates posts from GitHub repository READMEs (for
example `*-playground` repos).

The quickest way to run it uses the GitHub CLI's token, with nothing on disk:

    cd tools/generate-posts
    GITHUB_TOKEN=$(gh auth token) go run . -user=pfeilbr -dest=../../content/post

Or put a token in `tools/generate-posts/config.local.yaml` (gitignored) as
`github_access_token: "..."` and run `make generate-posts`.

**Configuration** is in `tools/generate-posts/config.yaml`:
- `repo_filters.include/exclude` — regexes selecting repos. They are
  **unanchored**: anchor a name that is a prefix of another repo's, and list
  deliberately removed posts under `exclude` so they aren't regenerated.
- `date_overrides` — date a post by last activity rather than repo creation
- `title_mappings` — override generated titles
- `casing_corrections` — words needing specific casing ("AWS", "CDK")
- `tags.*` — auto-tagging, per-repo tags, tag normalisation

## The media page (`/media/`)

Photos and video from Instagram, built from the instagram-archive project
(`~/projects/instagram-archive/archive`) or an official Instagram data export — no
scraping, no stored credentials. Files are re-encoded with all metadata
(including GPS) stripped, and served from a private S3 bucket behind
CloudFront; only `data/media.yaml` lives in the repo. **Nothing is published
until it is approved by hand.**

    make media-deps       # once
    make media-sync       # archive -> live: stage, approve all, encode, upload, commit, push

Or selectively: `make media-stage`, tick items in
`tools/instagram-media/build/review.html`, then `make media-release`.

See [`tools/instagram-media/README.md`](tools/instagram-media/README.md).

## Makefile targets

| Target | Does |
| --- | --- |
| **Site** | |
| `make dev` | Hugo dev server with live reload |
| `make build` | Production build (`hugo --minify`) |
| `make help` | List every target with a one-line description |
| `make verify` | Every `test-*` target below, then a production build and the i18n fallback check on it (not the live link check or Terraform) |
| **Posts** | |
| `make generate-posts` | Regenerate `generated-*.md` from GitHub |
| `make notes-strip` | Strip laptop-specific setup and B's own names (AWS profiles, SSO logins, home-directory paths, `cd ~/projects`, his account number, S3 buckets and Azure resources; `tools/generate-posts/local_setup.toml`) from the lab notes already in `content/post/`; the generator and `make github-refresh` apply the same rules |
| `make check-repo-links` | List posts whose repo link 404s for a visitor (live, needs network) |
| `make check-post-links` | Open every outbound link in posts, projects and guides; lists the gone ones (live, ~10 min) |
| `make links-rescue` | Point the gone ones at their Wayback Machine copy, or unlink them (`data/link_rewrites.json`; live, ~1 h) |
| `make resume-sync` | Rewrite /resume-full/ (all nine languages) from the master résumé in `~/projects/job-finder/resume/resume.json`; never hand-edit those pages |
| `make learn-pages` | Regenerate the per-path pages `content/learn/<path>.<lang>.md` from `data/learn.json` |
| `make check-learn-links` | Open every /learn/ link as an anonymous visitor (live, needs network) |
| `make courses-sync` | Publish the /teach courses from ~/projects/learn to /courses/ |
| `make check-course-links` | Open every course resource link as an anonymous visitor (live, needs network) |
| `make images-optimize` | Shrink heavy PNGs in content/ and static/ in place (needs ImageMagick) |
| `make images-rescue` | Rescue or retire remote images in posts that no longer load (live, needs network) |
| `make images-selfhost` | Self-host the Evernote screenshots posts still hotlink, as WebP in `static/images/remote/` (needs network, ImageMagick) |
| `make guides-pdf` | PDF of every architecture guide, for sharing and printing (needs Chrome) |
| **Movies** | |
| `make refresh` | Every content refresher in one run (`tools/refresh/refresh_all.py`): music, Twitch, YouTube subscriber counts, movies, GitHub, lab notes, repo links, courses, then Instagram: the instagram-archive project is brought up to date (a capture left on the clipboard is filed, new media downloaded, parked reels restored) and `/media/` republished (needs `aws sso login`). New posts reach the archive only from a harvest in the signed-in instagram.com tab: `make -C ~/projects/instagram-archive harvest-snippet`, paste it into the console, click COPY CAPTURE, then `make refresh STEPS="instagram media"`; the run says so when the last harvest is over a day old. Keeps going past a failed step and prints what each changed. `STEPS="music movies"` for some; `COMMIT=1` runs `make verify`, then commits and pushes only the files the successful steps own. `/ai/` is left to its Action |
| `make music-refresh` | Refresh `data/music.yaml` from YouTube: every public playlist on @pfeilbr whose embed actually plays, the saved ones in `tools/music/config.json`, track counts and top artists. Also runs every Thursday (`.github/workflows/music-refresh.yml`), committing only when something changed |
| `make subscriptions-refresh IDS=ids.txt` | Refresh the YouTube tab of `/subscriptions/` (`data/subscriptions.yaml`): subscriber counts from each channel's public page, new channels categorised or excluded in `tools/subscriptions/config.json`. `IDS` is the subscribed list from youtube.com/feed/channels (signed in; how-to in `tools/subscriptions/youtube.py`); without it, the listed channels are refreshed and none added or dropped |
| `make twitch-refresh` | Refresh follower counts in `data/twitch.yaml` from Twitch's public GraphQL (the lists themselves need the account's sign-in) |
| `make apps-icon` | Write an app's tile for `/apps/` to `static/images/apps/<KEY>.webp`, from its own icon (`FROM=`) or an emoji (`EMOJI=`) |
| `make apps-portal-sync` | Write every app of `data/apps.json` to the sign-in-only list behind apps.brianpfeil.com (Supabase, row-level security: only B's Google account reads it); `DRY=1` prints the SQL |
| `make food-publish` | Publish a food gallery to `/food/` (`KEY=` collection id; reads the media library's export from S3, uploads web sizes, writes `data/food.json`) |
| `make mtb-build` | Rebuild `data/mtb.json` for `/mountain-biking/` from `tools/mtb/page.yaml` as a local preview (photos under `static/mtb-local/`, never committed; `DRY_RUN=1`) |
| `make mtb-picker` | Pick which photos and videos each part of `/mountain-biking/` shows, in a new Chrome window (http://127.0.0.1:8791; Save rewrites `tools/mtb/page.yaml` and rebuilds the preview; `NO_OPEN=1`) |
| `make mtb-release` | The same, with the photos uploaded to the CDN and the data pointed at it (`DATA_ONLY=1`, `DRY_RUN=1`; `aws sso login` first) |
| `make food-combine` | Fold every `/food/` collection into the one "everything i eat" (sushi, chinese, everything else; every video kept). `food-publish` runs it |
| `make og-photos` | Share-card backdrops for `/media/`, `/food/` and `/movies/` with four of each page's photos (`assets/og/base-*.jpg`). `food-combine` and `make refresh` run it |
| `make movies-refresh` | Fill in and refresh `data/movies.json`: posters, scores, trailers, US streaming, nine languages |
| **GitHub** | |
| `make github-refresh` | Refresh `data/github.json`: every public repo, README excerpts, areas and learning paths for `/github/`. Also runs every Monday (`.github/workflows/github-refresh.yml`), committing only when something changed |
| **AI radar** | |
| `make social-kit` | Write `tools/social/build/kit.html`: ready-to-post copy per channel for every learn path, guide and course, one per weekday |
| `make devto-preview` | Convert the architecture guides to dev.to Markdown in `tools/social/build/devto/` |
| `make devto-push` | Create/update dev.to drafts of the guides, canonical to this site (needs `DEVTO_API_KEY`) |
| `make newsletter-send` | Send the issues in `tools/newsletter/issues/` that aren't in `sent.json` yet, through Buttondown (needs `BUTTONDOWN_API_KEY`); without the key, `python3 tools/newsletter/send.py` lists what's pending |
| `make test-newsletter` | Tests for the newsletter sender; every issue must parse and link only to this site |
| `make social-post` | Dry run: what the weekday Action posts next to Bluesky and Mastodon |
| `make ai-refresh` | Fetch every `/ai/` source and rewrite `data/ai.json` (the daily Action does this) |
| `make ai-i18n` | Write the `/ai/` UI strings into all nine i18n files |
| `make ai-digest` | Write today's briefing with Claude (needs `ANTHROPIC_API_KEY`; the daily Action does this) |
| **Media** | |
| `make media-deps` | Create the tool's venv |
| `make media-stage` | Read the archive (or `EXPORT=…`), update the approve list, build the review sheet |
| `make media-publish` | Encode and upload approved items, write `data/media.yaml` |
| `make media-release` | `media-publish`, then commit and push only the media files |
| `make media-sync` | Archive to live in one step: stage, approve every item, release (no-op when nothing is new) |
| `make media-status` | What is approved and what is live |
| `make media-picker` | Google Photos picker on http://127.0.0.1:8790: suggests photos and video of B alone by activity, publishes the picks |
| `make media-photos-publish` | Publish the Google Photos picks from the command line; `DATA_ONLY=1` rewrites `data/photos.yaml` without uploading |
| `make media-audit` | Every file the page references exists on the CDN (exits 1 if not) |
| `make media-posters` | Rebuild any near-black video poster, thumbnail and grid tile on the CDN from the first frame that is not black (needs AWS; does nothing when none are dark) |
| `make media-watch-install` | Install the launchd agent that stages exports from `~/Downloads` |
| `make media-watch-uninstall` | Remove the Downloads watcher |
| `make media-watch-status` | Whether the watcher is loaded, and its last runs |
| **Tests** | |
| `make test-tools` | `go vet` and Go tests for the post generator (as CI runs them) |
| `make test-media` | Python tests for the media tool |
| `make test-layout` | Build `/media/` from a fixture; check `/data/media.json` and the page in all nine languages |
| `make test-link-check` | Tests for the repo-link and post-link checkers |
| `make test-music` | Tests for the music page's playlist refresher |
| `make test-subscriptions` | Tests for the YouTube and Twitch subscription refreshers |
| `make test-apps` | Tests for the `/apps/` check, and a check of `data/apps.json` (verify also checks the built page and the `/apps/<key>/` short links) |
| `make test-mixer` | Tests for `/mixer/` (clip layout, crossfade curves, WAV encoding, YouTube link parsing and share links; node) |
| `make test-mtb` | Tests for the `/mountain-biking/` builder and its data check, and a check of `data/mtb.json` (strings in all nine languages; fails on a preview build) |
| `make test-food` | Tests for the `/food/` publisher, and a check of `data/food.json` |
| `make test-profiles` | Tests for the social-profile check (`tools/profiles/`) and the TikTok handle switch (`tiktok_handle.py`, run daily by `tiktok-handle.yml`); verify also checks every profile is linked on `/about/`, the home hero, the `sameAs` and the footer in all nine languages |
| `make test-movies` | Tests for the check that `/data/movies.<lang>.json` matches `movies.json` (verify runs the check on the build) |
| `make test-github` | Tests for the GitHub page's data refresher (Python) and its search (node) |
| `make test-learn-links` | Tests for the /learn/ link checker, and its offline check of data/learn.json |
| `make test-courses` | Tests for the course sync, and a privacy check of every published lesson |
| `make test-indexnow` | Tests for the IndexNow change detector |
| `make test-site-check` | Tests for the built-site link and taxonomy checker |
| `make test-image-rescue` | Tests for the dead-image rescue map and the Evernote self-hosting (every Evernote image in a post is mapped) |
| `make test-i18n` | Tests for, and a run of, the i18n consistency check |
| `make test-docs` | Every Makefile target has help text and is in the README |
| `make test-ci` | Checks of the CI setup: one Hugo version pinned in every workflow, every tool test suite run by verify and CI |
| `make lint` | actionlint (with shellcheck) over every workflow, as CI does |
| `make test-ai` | Unit tests for the AI radar, and its i18n block is current |
| `make test-ai-page` | Build `/ai/` from a fixture and with no data; check page, briefing, feed and home card in all nine languages |
| `make test-social` | Unit tests for the social kit, the Bluesky/Mastodon poster and the dev.to cross-poster |
| `make ig-carousel` | Instagram text carousels of the bipolar post (condensed + five-part series), with captions, in `tools/ig-carousel/build/review.html`; `ICLOUD=1` also copies them to iCloud Drive for posting from a phone |
| `make test-ig-carousel` | Unit tests for the Instagram carousel builder |
| `make test-drafts-extract` | Unit tests for the Drafts-backup extractor |
| **Infrastructure** | |
| `make tf-init` / `tf-plan` / `tf-validate` | Terraform, both stacks, S3 backend |

## Share cards and the social kit

Every page except the home page gets its own 1200×630 share card, drawn by
Hugo at build time (`partials/og-image.html`): the section, the title, the
avatar and the domain on `assets/og/base.png`. `tools/og/make_base.py`
writes that backdrop and the avatar mask; re-run it only to change the
design. The font is Inter's Latin subset, so zh/ja/ko pages use their
English translation's card. A page's own `image:` front matter still wins.

`make social-kit` writes a local page with copy for X, Bluesky, Threads,
Mastodon, LinkedIn and Facebook, Reddit and Hacker News submit links, and a
weekday calendar. It covers every learn path (the people-I-follow path
first), every guide and every course. "Open" pre-fills each composer; nothing
is posted for you. Links carry `utm_source=<channel>` for Analytics.

**Auto-posting.** `.github/workflows/social-post.yml` posts the next kit item
to Bluesky and Mastodon each weekday (`tools/social/post.py`), in kit order,
and commits `tools/social/posted.json`. Each channel keeps its own place in
the queue; a channel without its secrets is skipped. Bluesky gets the share
card as a link card; Mastodon builds its own from the page. To re-post
something, delete its entry from `posted.json`. To pause, disable the
workflow in the Actions tab.

**dev.to.** `tools/social/devto.py` turns the architecture guides, and each
/learn/ path as a list article ("Learn the cloud: 17 free resources"), into dev.to
*drafts* with `canonical_url` back here (callouts → blockquotes, SVG
diagrams → a described link to the original, share card as cover, one
series). Re-running updates the same drafts (`tools/social/devto.json`, or
a canonical-URL match on your account); published articles are left alone.
Run it from the Actions tab ("dev.to cross-post", uses the `DEVTO_API_KEY`
secret) or locally with `make devto-push`; `make devto-preview` only converts.

## CI and deployment

Two workflows run on every push to `main`:

- **Tests** — Go and Python test suites, the `/media/` render check, the i18n
  consistency and fallback check, a Hugo build with warnings surfaced, and
  `terraform fmt` + `validate` on both stacks. Runs on pull requests too.
- **Deploy to GitHub Pages** — `hugo --minify`, then publish.

Generated posts and `data/media.yaml` are produced locally and committed. CI
runs neither the post generator nor the media tool, so it needs no GitHub
token, no Instagram data and no AWS credentials.

AWS resources (the media bucket, its CDN and the Terraform state bucket) are
all Terraform-managed — see [`infra/README.md`](infra/README.md).
