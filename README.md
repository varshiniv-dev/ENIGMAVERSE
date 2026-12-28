# ENIGMAVERSE — Gamified Mystery Investigation, Cryptography & Python Forensics Platform

**ENIGMAVERSE** is a full-stack, narrative-driven mystery and detective platform built with **Flask**, **SQLite / PostgreSQL**, **Bootstrap 5**, **CodeMirror 5**, **Chart.js**, and the **Web Audio API**. Designed as an interactive Bureau of Investigation experience, it combines detective case archives, walk-through crime scenes, escape vaults, cryptographic puzzles, redacted memos, a hidden relay terminal, and sandboxed Python forensics trials.

---

## Key Features

- **The Omega Project (`/omega`):** A 7-chapter interconnected storyline (*The Missing File* → *The Omega Protocol*) whose unlock state and keyword fragments are computed live from player progress across every division.
- **Crime Investigation Division (`/investigations`):**
  - 7 hand-written multi-suspect case files with procedural noir SVG portraits and atmospheric photo scenes (overridable via `static/evidence/<EVIDENCE-ID>.jpg`).
  - **Interactive Evidence Board:** Drag-and-drop pinning, curved red-string connections with one-click unlink chips, **Timeline** tab (auto-extracted chronological events), embedded **Case Notes** (Field Journal backed), **document text highlighting**, and suspect contradiction flags.
- **Walk-Through & Generated Crime Scenes (`/crime`, `/scene/walkthrough`):**
  - Hand-built *Himalayan Snowfall Case* plus procedurally generated cases (with serious and comedy variants), interviews, evidence-gated deductions, and 3-tier culprit hints.
  - **Unique illustrated environments** per location (Snowcrest Lodge, Harbourside Lighthouse, Midnight Mountain Express, Observatory, Masquerade Villa, Flooded Archive, Night Market Warehouse, and park/fairground venues).
- **Puzzle Dimension & Series (`/puzzle-tab`, `/series`):**
  - 15 puzzle types, daily puzzle (UTC), and 6 progressive families (*Cipher Chain*, *Pattern Run*, *Scramble Vault*, *Riddle Run*, *Binary Wire*, *Telegraph Run*).
- **Special Investigation Modes:**
  - **Redacted Files (`/redacted`):** 5 classified Bureau memos where players deduce censored words with server-side validation and progressive hints.
  - **Bureau Relay Terminal (`/terminal`, shortcut `Ctrl+Shift+K`):** Safe simulated intelligence console with archive exploration and a Caesar-cipher hidden dead drop.
  - **Secret Vaults (`/vault`):** Multi-stage sequential escape chambers (*The Lost Pirate Vault*, *The Captain's Ledger*) with server-side lock validation.
- **Code Lab (`/programming`):** 12 structured Python modules with a dual-layer static AST security gate and isolated subprocess runner (`python -I`, 3-second timeout).
- **Dual-Theme Engine & Procedural Web Audio:** `FOUC`-free switching between **Midnight Noir** and **Light Archive**, plus looping Web Audio soundtrack, tense layer, SFX, and *Inspector Lumen* walking guide.
- **Operative Progression & Admin Console (`/admin`):** 7-tier rank ladder, streaks, achievements, Field Journal, Learning Journey analytics, leaderboard, and role-based admin management.

---

## Project Structure

```text
ENIGMAVERSE/
├── app.py                        # Application factory, CSRF setup & blueprint registration
├── config.py                     # Environment, security & DB configuration
├── database.py                   # Dual SQLite / PostgreSQL connection wrapper & schema
├── seed_programming.py           # Idempotent seeder for 12 Python trials
├── blueprints/                   # main, auth, game, play, board, journal, scene, admin
├── services/                     # Game logic, art, Omega arc, terminal, redacted files, AST runner
├── templates/                    # Jinja2 views (landing, dashboard, omega, investigation, scene, etc.)
├── static/                       # CSS themes, JS engines, icons & optional real evidence images
├── scripts/seed_data.py          # Master database seeding script
└── tests/                        # 22 pytest modules covering auth, cases, puzzles, Omega, terminal & redacted files
```

---

## Running Locally & Testing

```bash
pip install -r requirements.txt
pytest
python app.py
```

### Production / Vercel Environment Variables
- `SECRET_KEY` — Required in production (`VERCEL` or `FLASK_ENV=production`).
- `DATABASE_URL` — PostgreSQL connection string for persistent production accounts and progress (falls back to ephemeral `/tmp/enigmaverse.db` on Vercel if unset).
