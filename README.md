# ENIGMAVERSE — Gamified Investigation, Cryptography & Python Forensics Platform

**ENIGMAVERSE** is a full-stack, narrative-driven educational gaming platform built with **Flask**, **SQLite**, **Bootstrap 5**, **CodeMirror 5**, **Chart.js**, and the **Web Audio API**. Designed as an interactive Bureau of Investigation simulation, it transforms analytical reasoning, cryptography, and Python programming into sequential detective cases, escape vaults, and sandboxed coding trials.

---

## Key Features

- **Four Interactive Gameplay Dimensions:**
  - **Crime Investigation Division:** Multi-suspect forensic case files requiring timeline reconstruction, alibi cross-checking, and physical evidence deduction.
  - **Puzzle Dimension:** Cryptographic ciphers, logic grids, sequences, and riddles filterable by difficulty (`Easy`, `Medium`, `Hard`) and puzzle category with server-enforced timers.
  - **Secret Vault (Escape Chambers):** Sequential multi-stage rooms where solving each stage reveals one cipher digit needed to unseal the master vault lock.
  - **Programming Dimension (The Code Lab):** 12 structured Python modules spanning *Variables & Data Types*, *Conditionals*, *Loops*, *Functions*, *Strings*, *Lists & Tuples*, *Dictionaries & Sets*, *Number Problems*, *Searching & Sorting*, *Pattern Programming*, *Logical Problem Solving*, and *Basic Algorithms*.
- **Dual-Layer Sandboxed Python 3 Code Evaluator:**
  - **Static AST Security Gate:** Parses user code via Python's `ast` module prior to execution to block `import` statements, dunder attribute access (`__*`), and restricted builtins (`open`, `eval`, `exec`, `__import__`, `getattr`, `globals`).
  - **Isolated Subprocess Execution:** Runs candidate solutions using `python -I` inside a minimal `SAFE_BUILTINS` namespace with a 3-second timeout guard against infinite loops.
- **Narrative World-Building & Progression:**
  - **5-Character Story Cast:** Context-sensitive briefings from *Detective Nyx*, *Agent Raven*, *Professor Cipher*, *Byte*, and *The Archivist*.
  - **7-Sector Tactical World Map (`/world-map`):** Interactive mission atlas displaying live completion progress across all Bureau divisions.
  - **7-Tier Investigator Rank Ladder:** Progression from *Recruit* (Level 1) through *Trainee Detective*, *Field Investigator*, *Cipher Specialist*, *Senior Detective*, and *Master Investigator* to *Grand Archivist* (Level 7+).
- **Metacognitive Reflections & Telemetry:**
  - Post-solve reflection modals and an editable **Investigator Archive** capturing key takeaways, problem-solving strategies, and 1–5 difficulty/enjoyment ratings.
  - **My Learning Journey (`/learning-journey`):** Real-data **Chart.js** visualizations tracking 7-day solve velocity, dimension mastery, attempt precision, and completed Python topics.
- **Dual-Theme Engine & Procedural Web Audio:**
  - Zero-flash (`FOUC`-free) switching between **Midnight Noir** and **Light Archive**, dynamically synchronizing Bootstrap surfaces and CodeMirror syntax themes.
  - Zero-dependency **Web Audio API** engine (`EnigmaAudio`) delivering synthesized tactile SFX and a toggleable noir ambient drone.
- **Role-Based Admin Command Center (`/admin`):**
  - Manage challenges, publish/toggle Python Code Lab trials, and inspect anonymized pedagogical reflection analytics.

---

## Project Structure

```text
ENIGMAVERSE/
├── app.py                      # Application factory, CSRF setup & blueprint registration
├── config.py                   # Environment and database configuration
├── database.py                 # SQLite connection lifecycle & schema initialization
├── seed_programming.py         # Idempotent seeder for 12 Python trials & Code Lab badges
├── blueprints/
│   ├── decorators.py           # @login_required and @admin_required access guards
│   ├── auth/routes.py          # Registration, login, logout & session management
│   ├── main/routes.py          # Landing, Dashboard, World Map, Learning Journey, Profile & Leaderboard
│   ├── game/routes.py          # Investigations, Puzzles, Secret Vault, Code Lab & Reflections API
│   └── admin/routes.py         # Admin dashboard, Code Lab manager & Reflection analytics
├── services/
│   ├── auth_service.py         # Password hashing & investigator activity logging
│   ├── challenge_service.py    # Safe payload filtering, sequential unlock & answer validation
│   ├── code_runner_service.py  # AST security validator & isolated subprocess Python runner
│   ├── hint_service.py         # Progressive hint unlocking with XP penalty logic
│   ├── reflection_service.py   # Reflection validation, CRUD & admin aggregation queries
│   ├── scoring_service.py      # XP award formulas, level calculation & 7-tier rank titles
│   └── story_service.py        # 5-character briefings, 7-sector map metrics & Chart.js data
├── templates/                  # Jinja2 HTML views (Landing, Dashboard, Game, Admin, Components)
├── static/
│   ├── css/theme.css           # Midnight Noir & Light Archive CSS variables
│   ├── js/theme.js             # Anti-flash theme loader & CodeMirror theme sync
│   └── js/audio.js             # Procedural Web Audio SFX & ambient drone engine
├── scripts/seed_data.py        # Master database seeding CLI script
└── tests/                      # 12 automated pytest integration & unit tests