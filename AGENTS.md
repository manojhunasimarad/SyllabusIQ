# Agent guide

Follow `CLAUDE.md`. Before work, read `PROJECT_STATUS.md` (latest dated update), `BUILD_DECISIONS.md`, `ARCHITECTURE.md` and `app/README.md`.

`SyllabusIQ` is a single-user, local-first study app. Textbook text, notes, answers and learning history stay on the machine. Never inspect, log, issue, commit or transmit private `data/`. The pre-existing untracked `temp/` material is out of scope; do not inspect or commit it without a bounded owner request.

For public-source research, follow the boundary in `CLAUDE.md`: `public_github.py` is the fixed-host, unauthenticated GitHub API client; social sites open in the user's browser and are not scraped; every saved repository is a lead until original evidence is checked. GitHub-detected licenses and star changes are metadata, not proof of content rights or quality.

After application changes, run `python -m unittest` from `app/`. Do not claim a live GitHub integration test unless a live request was deliberately run and recorded separately from mocked tests. Ask before paid services, broad architecture changes or new persistent network behavior.
