dev: ## Hugo dev server with live reload
	hugo server --watch --disableFastRender --forceSyncStatic --buildDrafts

build: ## Production build (hugo --minify)
	hugo --minify

verify: test-tools test-media test-layout test-link-check test-learn-links test-courses test-indexnow test-site-check test-image-rescue test-i18n test-docs test-github test-music test-subscriptions test-ai test-ai-page test-social test-newsletter test-ig-carousel test-drafts-extract test-movies test-apps test-mixer test-food test-mtb test-profiles test-ci ## Every test suite, then a production build and the i18n fallback check
	hugo --minify --printI18nWarnings --printPathWarnings
	python3 tools/i18n-check/check_i18n.py --public public
	python3 tools/site-check/check_site.py --public public
	python3 tools/site-check/check_structure.py --public public
	python3 tools/github-repos/check_page.py --public public
	python3 tools/movies/check_payload.py --public public
	python3 tools/apps/check_page.py --public public
	python3 tools/profiles/check_profiles.py --public public

generate-posts: ## Regenerate generated-*.md posts from GitHub
	cd tools/generate-posts && go run . -user=pfeilbr -dest=../../content/post -debug

notes-strip: ## Strip laptop-specific setup and B's own names (tools/generate-posts/local_setup.toml) from the lab notes already in content/post (no GitHub; a no-op when clean)
	cd tools/generate-posts && go run . -strip-existing -dest=../../content/post

test-tools: ## go vet and Go tests for the post generator (as CI runs them)
	cd tools/generate-posts && go vet ./... && go test ./...

# --- Instagram media page (/media/) ---------------------------------------
# Source: the instagram-archive project (~/projects/instagram-archive/archive, set in
# tools/instagram-media/config.yaml) by default; EXPORT=… uses an Instagram
# "Download your information" zip instead.
#   make media-deps
#   make media-stage EXPORT=~/Downloads/instagram-export.zip
#   open tools/instagram-media/build/review.html   # tick what should be public
#   make media-publish EXPORT=~/Downloads/instagram-export.zip

EXPORT ?=
SOURCE = $(if $(EXPORT),--export $(EXPORT),)

media-deps: ## Create the media tool's venv
	cd tools/instagram-media && python3 -m venv .venv && .venv/bin/pip install -q -r requirements.txt

media-stage: ## Read the archive (or EXPORT=…), update the approve list, build the review sheet
	cd tools/instagram-media && .venv/bin/python pull.py stage $(SOURCE)

media-publish: ## Encode and upload approved items, write data/media.yaml
	cd tools/instagram-media && .venv/bin/python pull.py publish $(SOURCE)

# publish, then commit and push data/media.yaml and the manifest — only those.
media-release: ## media-publish, then commit and push only the media files
	cd tools/instagram-media && .venv/bin/python pull.py release $(SOURCE)

# Every file the page references exists on the CDN; exits 1 if any are missing.
media-sync: ## Archive to live: stage, approve every item, release (repeatable; no-op when nothing is new)
	cd tools/instagram-media && .venv/bin/python pull.py sync $(SOURCE)

media-audit: ## Check every file the page references exists on the CDN
	cd tools/instagram-media && .venv/bin/python pull.py audit

media-posters: ## Rebuild near-black video posters and tiles on the CDN from a non-black frame (needs AWS; a no-op when none are dark)
	cd tools/instagram-media && .venv/bin/python repair_posters.py

media-status: ## What is approved and what is live
	cd tools/instagram-media && .venv/bin/python pull.py status

# A launchd agent that stages an Instagram export as soon as it lands in
# ~/Downloads. It only stages; approving and publishing stay manual.
media-watch-install: ## Install the launchd agent that stages exports from ~/Downloads
	tools/instagram-media/.venv/bin/python tools/instagram-media/watch_downloads.py --install

media-watch-uninstall: ## Remove the Downloads watcher
	tools/instagram-media/.venv/bin/python tools/instagram-media/watch_downloads.py --uninstall

media-watch-status: ## Is the watcher loaded, and its last runs
	tools/instagram-media/.venv/bin/python tools/instagram-media/watch_downloads.py --status

# The Google Photos picker: a local web app that suggests photos and videos
# of B alone (screened on-device with Apple Vision) for the category
# sections of /media/, and publishes the picks. See tools/instagram-media/README.md.
media-picker: ## Google Photos picker on http://127.0.0.1:8790 (suggest, pick, publish)
	cd tools/instagram-media && .venv/bin/python pull.py picker

media-photos-publish: ## Publish the Google Photos picks without the picker page (DATA_ONLY=1: no upload)
	cd tools/instagram-media && .venv/bin/python pull.py photos-publish $(if $(DATA_ONLY),--data-only,)

test-media: ## Python tests for the media tool
	cd tools/instagram-media && .venv/bin/python -m unittest discover -s tests

test-layout: ## Build /media/ from a fixture; check /data/media.json and the page in all nine languages
	python3 tools/instagram-media/tests/check_layout.py --build

test-link-check: ## Tests for the repo-link and post-link checkers
	python3 -m unittest discover -s tools/link-check -p 'test_*.py'

test-learn-links: ## Tests for the /learn/ link checker, its offline check of data/learn.json, and the path pages are current
	python3 -m unittest discover -s tools/learn-links -p 'test_*.py'
	python3 tools/learn-links/check_learn_links.py --offline
	python3 tools/learn-links/path_pages.py --check

resume-sync: ## Rewrite /resume-full/ in all nine languages from ~/projects/job-finder/resume/resume.json
	python3 tools/resume/sync.py

learn-pages: ## Regenerate content/learn/<path>.<lang>.md (one page per /learn/ path) from data/learn.json
	python3 tools/learn-links/path_pages.py

test-courses: ## Tests for the course sync, and a privacy check of every published lesson
	python3 -m unittest discover -s tools/courses -p 'test_*.py'

test-indexnow: ## Tests for the IndexNow change detector
	python3 -m unittest discover -s tools/indexnow -p 'test_*.py'

test-site-check: ## Tests for the built-site link and taxonomy checker
	python3 -m unittest discover -s tools/site-check -p 'test_*.py'

test-image-rescue: ## Tests for the dead-image rescue map
	python3 -m unittest discover -s tools/image-rescue -p 'test_*.py'

# Live and network-bound, so not part of verify: lists posts whose repo
# link 404s for a visitor (the repo went private or was deleted).
test-docs: ## Every Makefile target has help text and is in the README
	python3 -m unittest discover -s tools/docs-check -p 'test_*.py'
	python3 tools/docs-check/check_docs.py

lint: ## actionlint (with shellcheck) over every workflow, as CI does (brew install actionlint shellcheck)
	@command -v actionlint >/dev/null || { echo "actionlint not installed: brew install actionlint shellcheck" >&2; exit 1; }
	actionlint

test-ci: ## Checks of the CI setup: one Hugo version pinned in every workflow, every tool test suite run by verify and CI
	python3 -m unittest discover -s tools/ci-check -p 'test_*.py'
	python3 tools/ci-check/check_ci.py

test-i18n: ## Tests for, and a run of, the i18n consistency check
	python3 -m unittest discover -s tools/i18n-check -p 'test_*.py'
	python3 tools/i18n-check/check_i18n.py

# Every sourced page in one run (music, Twitch, YouTube, movies, GitHub, lab
# notes, repo links, courses, media when its archive and AWS are there).
# STEPS="music movies" for a subset; COMMIT=1 verifies, commits and pushes.
refresh: ## Run every content refresher (tools/refresh/refresh_all.py); STEPS=… for some, COMMIT=1 to verify, commit and push
	python3 tools/refresh/refresh_all.py $(STEPS) $(if $(COMMIT),--commit)

# Add a movie to data/movies.json as {"title": …, "year": …} (or "imdb": "tt…"), then run this.
music-refresh: ## Refresh data/music.yaml (and the track lists /mixer/ reads, data/music_tracks.json) from my public YouTube Music playlists
	python3 tools/music/refresh.py

test-music: ## Tests for the music page's playlist refresher
	python3 -m unittest discover -s tools/music -p 'test_*.py'

# IDS = channel ids from youtube.com/feed/channels (signed in; see the script's
# docstring). Without IDS it refreshes the channels already listed.
subscriptions-refresh: ## Refresh data/subscriptions.yaml (YouTube tab): subscriber counts, new channels with IDS=…
	python3 tools/subscriptions/youtube.py $(if $(IDS),--ids $(IDS))

twitch-refresh: ## Refresh follower counts in data/twitch.yaml (public; the lists need sign-in)
	python3 tools/subscriptions/twitch.py

test-subscriptions: ## Tests for the YouTube and Twitch subscription refreshers
	python3 -m unittest discover -s tools/subscriptions -p 'test_*.py'

movies-refresh: ## Fill in and refresh data/movies.json (posters, scores, trailers, streaming)
	python3 tools/movies/refresh.py

test-movies: ## Tests for the per-language /data/movies.<lang>.json check
	python3 -m unittest discover -s tools/movies -p 'test_*.py'

# Add an app to /apps/: an entry in data/apps.json, apps_blurb_<key> in all
# nine i18n files, then its tile. Its short link /apps/<key>/ is automatic.
apps-icon: ## Write an app's /apps/ tile, static/images/apps/<KEY>.webp (KEY=… FROM=icon.png, or EMOJI=… [COLORS=top,bottom])
	uv run --with pillow tools/apps/icon.py --key $(KEY) $(if $(FROM),--from $(FROM),--emoji $(EMOJI) $(if $(COLORS),--colors '$(COLORS)'))

apps-portal-sync: ## Write every app of data/apps.json to the sign-in-only list behind apps.brianpfeil.com (DRY=1 prints the SQL)
	python3 tools/apps/portal_sync.py $(if $(DRY),--dry-run)

test-mixer: ## Tests for /mixer/ (clip layout, fades, WAV, YouTube link parsing)
	node --test tools/mixer/mixer.test.mjs

test-apps: ## Tests for the /apps/ check, and a check of data/apps.json (verify also checks the built page and short links)
	python3 -m unittest discover -s tools/apps -p 'test_*.py'
	python3 tools/apps/check_page.py

# Add a food gallery to /food/: the media library exports it (publish/scripts/food_gallery.py
# in ~/projects/media, kept in S3), this makes the web sizes, uploads them and writes data/food.json.
food-publish: ## Publish a food gallery to /food/ (KEY=<collection id> [SRC=dir|s3://…] [DATA_ONLY=1] [DROP=<key it replaces>]), folded into the one collection
	uv run --with pillow tools/food/publish.py $(KEY) $(if $(SRC),--src $(SRC),) $(if $(DATA_ONLY),--data-only,) $(foreach d,$(DROP),--drop $(d))
	$(MAKE) food-combine

# /food/ is ONE collection, "everything i eat" (B, 2026-12-07): sections merged, every video kept.
food-combine: ## Fold every /food/ collection into one (sushi, chinese, everything else)
	python3 tools/food/publish.py everything-i-eat --combine --title "everything i eat" --subtitle "sushi, chinese and more · 2019 to now"
	$(MAKE) og-photos

og-photos: ## Share-card backdrops for /media/, /food/, /movies/ with four of their photos (assets/og/base-*.jpg; a no-op when unchanged)
	uv run -q --with pillow tools/og/photo_cards.py

test-food: ## Tests for the /food/ publisher, and a check of data/food.json
	python3 -m unittest discover -s tools/food -p 'test_*.py'

# /mountain-biking/ is drawn from data/mtb.json: the hand-edited tools/mtb/page.yaml joined with the Instagram
# items in data/media.yaml, plus web sizes of the page's own photos. A plain build is a preview (photos in
# static/mtb-local/, "local": true), which test-mtb refuses to let ship; mtb-release puts the photos on the CDN.
mtb-build: ## Rebuild data/mtb.json for /mountain-biking/ from tools/mtb/page.yaml (preview: photos stay local) ([DRY_RUN=1])
	uv run --with pillow --with pyyaml tools/mtb/build.py $(if $(DRY_RUN),--dry-run,)

mtb-release: ## Rebuild data/mtb.json for /mountain-biking/ from tools/mtb/page.yaml and upload its photos to the CDN ([DATA_ONLY=1] [DRY_RUN=1]; aws sso login first)
	uv run --with pillow --with pyyaml tools/mtb/build.py --release $(if $(DATA_ONLY),--data-only,) $(if $(DRY_RUN),--dry-run,)

mtb-picker: ## Pick the photos and videos on /mountain-biking/ in a new Chrome window (http://127.0.0.1:8791; Save rewrites tools/mtb/page.yaml and the preview)
	uv run --with pillow --with pyyaml tools/mtb/picker.py $(if $(NO_OPEN),--no-open,)

test-mtb: ## Tests for the /mountain-biking/ builder and its data check, and a check of data/mtb.json (strings in all nine languages, no preview build)
	python3 -m unittest discover -s tools/mtb -p 'test_*.py'
	python3 tools/mtb/check_data.py

test-profiles: ## Tests for the social-profile check and the TikTok handle switch (verify runs it against the built site)
	python3 -m unittest discover -s tools/profiles -p 'test_*.py'

# Every public repo of pfeilbr, classified into areas and learning paths
# (tools/github-repos/config.json). Needs `gh auth login`.
github-refresh: ## Refresh data/github.json from GitHub (repos, READMEs, areas, learning paths)
	python3 tools/github-repos/refresh.py

test-github: ## Tests for the GitHub page's data refresher and its search
	python3 -m unittest discover -s tools/github-repos -p 'test_*.py'
	node --test tools/github-repos/search.test.mjs

# /ai/: the daily AI radar. The GitHub Action ai-radar.yml runs ai-refresh
# every morning and deploys; run it by hand to see today's sources locally.
ai-refresh: ## Fetch every /ai/ source and rewrite data/ai.json (merges, keeps yesterday's on failure)
	python3 tools/ai-radar/radar.py

ai-i18n: ## Write the /ai/ UI strings (tools/ai-radar/i18n_strings.py) into all nine i18n files
	python3 tools/ai-radar/i18n_strings.py

social-kit: ## Write the posting kit (tools/social/build/kit.html): copy per channel for every learn path, guide and course
	python3 tools/social/kit.py

devto-preview: ## Convert the architecture guides to dev.to Markdown in tools/social/build/devto/ (no network)
	python3 tools/social/devto.py

devto-push: ## Create/update dev.to drafts of the guides, canonical to this site (needs DEVTO_API_KEY)
	python3 tools/social/devto.py --push

social-post: ## Dry run: show what the weekday Action would post next to Bluesky and Mastodon
	python3 tools/social/post.py

test-social: ## Unit tests for the social kit, poster and dev.to cross-poster
	python3 -m unittest discover -s tools/social/tests

test-newsletter: ## Tests for the newsletter sender, and a check of every issue and the sent ledger
	python3 -m unittest discover -s tools/newsletter -p 'test_*.py'

newsletter-send: ## Send newsletter issues not yet in tools/newsletter/sent.json through Buttondown (needs BUTTONDOWN_API_KEY)
	python3 tools/newsletter/send.py --send

ig-carousel: ## Instagram text carousels of the bipolar post (tools/ig-carousel/build/review.html; ICLOUD=1 also copies them to iCloud Drive; needs Chrome, poppler)
	python3 tools/ig-carousel/carousel.py $(if $(ICLOUD),--icloud)

test-ig-carousel: ## Unit tests for the Instagram carousel builder
	python3 -m unittest discover -s tools/ig-carousel -p 'test_*.py'

test-drafts-extract: ## Unit tests for the Drafts-backup extractor
	python3 -m unittest discover -s tools/drafts-extract -p 'test_*.py'

test-ai: ## Unit tests for the AI radar, and a check that its i18n block is current
	python3 -m unittest discover -s tools/ai-radar/tests
	python3 tools/ai-radar/i18n_strings.py --check

test-ai-page: ## Build /ai/ from a fixture and with no data; check page, briefing, feed and home card in all nine languages
	python3 tools/ai-radar/check_page.py --build

ai-digest: ## Write today's AI briefing with Claude (needs ANTHROPIC_API_KEY and the tool's venv)
	cd tools/ai-radar && ([ -d .venv ] || (python3 -m venv .venv && .venv/bin/pip install -q -r requirements.txt)) && .venv/bin/python digest.py

check-repo-links: ## List posts whose repo link 404s for a visitor (live, needs network)
	python3 tools/link-check/check_repo_links.py

check-post-links: ## Open every outbound link in posts, projects and guides (live, needs network, ~10 min)
	@d=$$(mktemp -d) && hugo --quiet -d $$d && python3 tools/link-check/check_post_links.py --public $$d --json $$d/post-links.json; s=$$?; echo "results: $$d/post-links.json"; exit $$s

links-rescue: ## Point dead outbound links in posts at their Wayback Machine copy, or unlink them (data/link_rewrites.json; live, needs network, ~1 h)
	@d=$$(mktemp -d) && hugo --quiet -d $$d && (python3 tools/link-check/check_post_links.py --public $$d --json $$d/post-links.json; true) && python3 tools/link-check/rescue_links.py --results $$d/post-links.json --public $$d --apply

check-learn-links: ## Open every /learn/ link as an anonymous visitor (live, needs network)
	python3 tools/learn-links/check_learn_links.py

# Pull lessons from the learn project into /courses/ (redacted, privacy-gated).
courses-sync: ## Publish the /teach courses from ~/projects/learn to /courses/
	python3 tools/courses/sync_courses.py

check-course-links: ## Open every course resource link as an anonymous visitor (live, needs network)
	python3 tools/courses/check_course_links.py

# Quantizes PNGs over 300 KB when it's clearly smaller and visually close.
images-optimize: ## Shrink heavy PNGs in content/ and static/ in place (needs ImageMagick)
	python3 tools/images/optimize_pngs.py --apply

# Dead remote images: Wayback copy if there is one, else a short note.
images-rescue: ## Rescue or retire remote images in posts that no longer load (live, needs network)
	python3 tools/image-rescue/rescue.py --apply

# Run before images-rescue: it maps the live ones, so rescue only sees the dead.
images-selfhost: ## Self-host the Evernote screenshots posts still hotlink, as WebP (needs network, ImageMagick)
	python3 tools/image-rescue/selfhost.py --apply
# Print the architecture guides to static/architecture/<slug>.pdf (only changed ones).
guides-pdf: ## PDF of every architecture guide, for sharing and printing (needs Chrome)
	python3 tools/guides-pdf/make_pdfs.py


# --- Terraform (infra/) ---------------------------------------------------
# State lives in S3 (infra/backend.hcl). The provider comes from a local
# mirror when there is one, because the registry download has been
# unreliable here; populate it with
# `python3 infra/scripts/fetch_provider.py --detach`. Without the mirror,
# init falls back to the registry instead of failing outright.
TF_MIRROR := $(HOME)/.terraform.d/plugin-mirror
TF_INIT = terraform init -input=false -backend-config=$(1) $(if $(wildcard $(TF_MIRROR)),-plugin-dir=$(TF_MIRROR))

tf-init: ## Terraform init, both stacks, S3 backend + local provider mirror
	cd infra && $(call TF_INIT,backend.hcl)
	cd infra/bootstrap && $(call TF_INIT,../backend.hcl)

tf-plan: ## Terraform plan, both stacks
	cd infra && terraform plan -input=false
	cd infra/bootstrap && terraform plan -input=false

tf-validate: ## terraform fmt -check and validate, both stacks (as CI does)
	cd infra && terraform fmt -check -recursive && terraform validate
	cd infra/bootstrap && terraform validate


help: ## List every target
	@awk 'BEGIN {FS = ":.*## "} /^[a-z0-9-]+:.*## / {printf "  \033[1m%-22s\033[0m %s\n", $$1, $$2}' $(MAKEFILE_LIST)

.PHONY: test-mixer apps-portal-sync resume-sync lint test-ci test-drafts-extract test-ig-carousel test-newsletter test-subscriptions media-posters notes-strip check-post-links links-rescue test-movies apps-icon test-apps test-profiles learn-pages social-kit social-post devto-preview devto-push test-social help dev build verify generate-posts music-refresh test-music movies-refresh ai-refresh ai-i18n ai-digest test-ai test-ai-page github-refresh test-github test-tools media-deps media-stage media-publish media-release media-sync media-audit media-status media-watch-install media-watch-uninstall media-watch-status test-media test-layout test-link-check test-learn-links test-courses test-indexnow test-site-check test-image-rescue test-i18n test-docs check-repo-links check-learn-links courses-sync check-course-links images-optimize images-rescue images-selfhost tf-init tf-plan tf-validate guides-pdf
