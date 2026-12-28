# What changed in this version

## Security
- Vault stage payloads no longer send `vault_digit` or `stage_note` to the client-side payload (the digit is still returned on a correct solve).
- `SECRET_KEY` is required when running on Vercel or with `FLASK_ENV=production`. Dev fallback is kept for local use only.
- Session cookies: HttpOnly, SameSite=Lax, and Secure in production.
- Login throttling is now keyed by client IP + username, so an attacker can no longer lock out a real player from another network.

## Bugs
- `app.py` no longer calls `create_app()` a second time at import (this also stops seed data printing twice and lets the boot-error fallback page work).
- Replaced deprecated `datetime.utcnow()` in the timer logic and tests.

## Tests
- Added `tests/test_hardening.py` (3 tests). Total: 15 passing.

## Not included (planned, bigger changes)
- Postgres migration: the app still uses SQLite. On Vercel the database lives in `/tmp` and is wiped, so accounts and progress will NOT persist in production yet.
- Login throttle is still in memory per server instance (a proper fix needs a shared store like Postgres or Redis).
- Code Lab still runs user Python on the server (planned move to in-browser Pyodide).
- Cinematic crime-scene prototype and PWA/APK work from the master plan.

## Version 2: theme and colour
Why the light theme was broken:
- `theme.css` and `theme.js` were only loaded on dashboard pages. The investigations, puzzles, vault, Code Lab, and landing pages never got them, so the toggle did nothing there.
- `<html>` was hard-coded to `data-bs-theme="dark"`, so Bootstrap components (text, forms, modals) stayed dark in light mode.
- Dashboard CSS used legacy variables (`--gold`, `--text-primary`, ...) that were never remapped for light mode, so nav text was nearly invisible.
- The cinematic intro and some inline styles were hard-coded dark.

What changed:
- Both theme files are loaded in `base.html`, and the theme is applied before first paint (no flash).
- The toggle sets both `data-theme` and `data-bs-theme`, and works on every page.
- Light palette is now warm paper, ink text, burgundy, and ochre, as the Master Plan describes. Dark palette kept, with more accent colour.
- Each game area has its own accent: Investigations = crimson, Puzzle Dimension = teal, Secret Vaults = gold, Code Lab = plum. Accents show on card top bars, pins, active nav, and a background glow.
- Legacy CSS variables are remapped for both themes.
- Cinematic intro follows the theme.
- Removed duplicate loads of `desk_fx.js` and `theme.js` in the dashboard layout.

Not yet visually checked: admin pages, profile and settings, register page, Code Lab workspace, leaderboard, and mobile widths.

## Version 3: player features from the Master Plan
- **Daily puzzle:** one puzzle per day, the same for every player, rotating through the Puzzle Dimension set. Replaces the old "first unsolved" briefing. Uses the server's date (UTC).
- **Save for later (bookmarks):** a button on each puzzle. Saved puzzles appear in the Field Journal until solved.
- **Field Journal:** a new page (sidebar link) with saved puzzles, your private notes per puzzle (2,000 character limit), and the techniques you have used.
- **Technique explanations:** after solving a puzzle, a panel explains the technique, why the answer works, and what to look for next time. Covers all 15 puzzle types.
- **Tests:** 7 new tests in `tests/test_features.py`. Total: 22 passing.
- Hidden the duplicate floating theme toggle on dashboard pages.

Still not built from the plan: cinematic walk-through crime scenes, secret-code gateways into puzzle worlds, authored character chat with daily allowance, unresolved-leads board, Postgres (data still resets on Vercel), Pyodide Code Lab, and the APK.

## Version 4: walk-through scene, authored interviews, leads, deduction
- **The Himalayan Snowfall Case:** a playable scene at /scene/walkthrough. Move with arrow keys or WASD, the on-screen pad, or by clicking. Press E or tap Inspect to examine five objects. Each object can reveal evidence.
- **Authored interviews:** three suspects with dialogue choices. Some choices stay locked until you have the right evidence. Answers that reveal new clues are authored on the server.
- **Deduction:** you must gather at least 3 pieces of evidence before accusing anyone. The server checks the accusation. The browser never sees the answer.
- **Unresolved Leads:** a card on the dashboard built from real progress: uninspected objects, suspects not questioned, an accusation you can now make, and unsolved case files.
- **Snowfall Scene** is in the sidebar.
- Scene progress is saved per player. Your position on the map is not saved (you start at the lodge door on each visit).
- **Tests:** 7 new tests in `tests/test_scene.py`. Total: 29 passing.
- Checked in a real browser: the scene runs with no JavaScript errors, the keyboard inspection works, and both themes render.

## Still not built
- Postgres migration. This needs your database connection string. Until it's done, accounts and progress reset on Vercel.
- Pyodide Code Lab (moving user Python into the browser).
- Android APK (needs Android build tools and a real device).
- Secret-code gateways into a new puzzle world.
- Additional scenes, a 2.5D upgrade, and player-to-player chat with moderation.

## Version 5: choose your path, generated crime scenes
- **Choice screen (/play):** after login, players choose between Enter a Crime Scene and Just Solve Puzzles. The sidebar has "Choose Your Path" to return here.
- **Crime path (/crime):** shows three generated cases plus the hand-built Snowfall case. "Skip these, show new cases" reshuffles the list. Each generated case has a Skip button on its card and on the scene page.
- **Generated cases (/crime/<seed>):** each seed builds a unique case: a location, a victim, three suspects, five objects to inspect, and interviews. The same seed always gives the same case, so the server rebuilds it and the answer is never sent to the browser.
- **Solvability guaranteed by testing:** a test plays 40 generated cases through the real game rules (inspect everything, ask every unlocked question, accuse) and checks that the culprit is always provable.
- **Puzzle path (/play/puzzles):** shows four puzzles to choose from, with a "Show me others" button. Solving a puzzle shows a lead: "Follow the lead to a crime scene," or "Keep solving puzzles."
- **Tests:** 7 new tests in `tests/test_generated_scenes.py`. Total: 36 passing.
- Checked in a real browser: login lands on the choice screen, the crime list and a generated scene load with no JavaScript errors, and both themes render.

Notes:
- Generated cases use six locations, ten victims, and eight suspects. Each case is different, but the wording is drawn from fixed templates. Adding more templates is the easiest way to add variety.
- The puzzle path's "solve leads to crime" invitation appears on the puzzle's completed page. It is not yet shown on the puzzle list.
- Login now always lands on the choice screen. Admins still go to the admin console.

## Still not built
- Postgres migration (needs your connection string). Accounts and progress reset on Vercel until this is done.
- Pyodide Code Lab, Android APK, secret-code gateways into a new puzzle world, and player chat with moderation.


## Version 12: Evidence board, new cold case, copy protection
- **Evidence board:** pin evidence to the board by dragging, connect two pins with a string (the string arcs between them), remove a pin with a double-click, or clear the board. The board is saved for each player and comes back on the next visit. Only evidence from the case can be pinned or linked.
- **New case:** Case #04, The Lighthouse Signal. Hand-written, 4 suspects, 5 documents. It is added automatically, including on existing databases.
- **CASE CLOSED stamp** appears when you solve a case.
- **Typewriter** effect on the incident summary.
- **Copy protection:** case text, puzzle content, and answers cannot be selected or copied. Form fields, the code editor, and drag-and-drop still work. Note: no website can fully stop copying (a screenshot or the browser's developer tools always show the text), so the real protection is keeping answers on the server.
- Tests: 46 passing on SQLite and on PostgreSQL.


## Version 13: soundtrack, puzzle series, bug fixes
- **Soundtrack:** a looping groove plays throughout the site (generated in the browser, nothing to download). Clues, interviews, and wrong accusations switch to a tense layer (low drone, heartbeat, dissonant bells) and fade back. A solved case plays a short victory sting. The button in the top bar turns the music on or off, and your choice is remembered.
  - Note: the music starts after your first click or key press (browsers require this). Playback restarts on each new page, so there is a brief pause when you move between pages.
- **Puzzle series** (/series): three families, each unlocking one trial at a time.
  - Cipher Chain: 11 trials of shifted messages.
  - Pattern Run: 16 trials of number sequences.
  - Scramble Vault: 11 trials of scrambled words.
  The server enforces the unlock order, so the next trial can't be opened or answered early. Series trials are kept off the random lists.
- **Bug fixes:**
  - Admin Code Lab and Reflections pages linked to a missing page (admin.dashboard). Fixed.
  - Unused imports removed.
  - PostgreSQL: literal % signs in queries were being read as placeholders. Fixed.
- **Tests:** 54 passing on SQLite and on PostgreSQL.

## Not yet built
- The 100-case library, with linked documents, photos, and highlighting. Only Case #04 is hand-written so far.
- Document highlighting and connections between files on the board.
- Case-specific hints and a silly-premise case generator.
- Unlocking a hidden room after collecting 4 vault clues.
- Music that continues across page loads without a pause.


## Version 14: music, Puzzle Tab, more puzzles, comedy cases, second vault
- **Music rebuilt.** The track is rendered once as a 38-second loop and played by the audio engine, not scheduled by timers, so it no longer cuts out. The position in the song is remembered for the session, so it carries on from the same place on the next page. Clues switch to a tense loop, which fades back.
- **Puzzle Tab** (Puzzle Dimension in the sidebar): every puzzle type, with a plain description and how many trials and how many are solved. Choose a type to see its puzzles and play them.
- **Three new puzzle families** (each unlocks one trial at a time):
  - Riddle Run: 16 riddles with one-word answers.
  - Binary Wire: 12 words sent as 8-bit code.
  - Telegraph Run: 12 words in Morse code.
- **Comedy cases:** about half of the generated crime scenes are now silly, such as "The Case of the Golden Trophy" or "The Case of the Birthday Ice Cream Tub." The crime list shows five cases.
- **The Captain's Ledger** (second vault): opens only after The Lost Pirate Vault (4729) is unsealed. Four stages, master code 1837. Until then the vault shows as sealed.
- **Bug fix:** PostgreSQL treats a percent sign in a query as a placeholder. All queries are now escaped correctly.
- **Tests:** 60 passing on SQLite and on PostgreSQL.

## Still to build
- Documents you can highlight, and string connections between documents and photos on the case board.
- Hints that point toward the culprit, for each generated case.
- Hand-written silly cases with real documents (the generated ones use the same clue templates).


## Version 15: puzzle sets and the Next puzzle key
- Every puzzle page shows its set: all the puzzles of the same type (for example every Caesar Cipher, including the Cipher Chain trials), in order, with a tick for each one you have solved. Any of them can be opened from the list.
- After solving a puzzle, a Next puzzle key takes you straight to the next one of the same type. The debrief's Continue button does the same.
- At the end of a set, the page says "END OF THIS SET" and offers Explore other puzzles, which opens the Puzzle Tab.
- Vault stages do not show a set, because they are played in order.
- Tests: 65 passing on SQLite and on PostgreSQL.


## Version 16: document highlighting, photo evidence, culprit hints, three new cases
- **Highlight in documents:** select words in any case document and press Highlight. Highlights are saved for you and are still there when you come back. Click a highlight to remove it. Only text that really appears in the document can be highlighted. Copying is still blocked.
- **Photo evidence:** some documents are photographs with a caption. Drag them onto the board with the other documents.
- **Drag handle:** documents are dragged by their header, so you can select text in them without dragging.
- **Detective's hints** on every scene: three hints unlock one at a time, from a nudge to a clear pointer.
- **Three new hand-written cases**, each with real documents and photos:
  - Case #05, The Stolen Golden Trophy.
  - Case #06, The Ice Cream Getaway. The thief was found eating an ice cream in the park.
  - Case #07, The Missing Robot Dog.
- **Tests:** 72 passing on SQLite and on PostgreSQL.

## Still to build
- Strings connecting a document to a photo on the board (the board already connects any two pinned items).
- More hand-written cases beyond the first seven.


## Version 17: the Inspector, portraits, paper files, and a richer station
- **Inspector Lumen**, a small walking detective. He walks along the bottom of every page, pauses, looks around, and gives tips in a speech bubble. Click him for a tip. He can be turned off.
- **Suspect portraits** drawn for every suspect. Each portrait is generated from the suspect's name, so the same person always looks the same.
- **Photo scenes** drawn to match each photograph's caption.
- **Real pictures:** place an image named after the evidence ID (for example `static/evidence/EV-501.jpg`) and it replaces the drawn photo automatically.
- **Paper case files:** documents look like typed paper, with a tape strip and a stamped reference.
- **Tests:** 76 passing on SQLite and PostgreSQL.

## Notes
- The suspect portraits and photo scenes are drawn by the site. They are not AI-generated images. To use AI-generated pictures, generate them with an image tool and save them as described above.

## Version 18: Omega Project, Evidence Board upgrade, Relay Terminal, Redacted Files & visual overhaul
- **Layout & navigation cleanup:** Deduplicated Google Fonts requests in `base.html` and `dashboard/_layout.html`, eliminated duplicate theme toggle DOM on HQ pages, fixed the stray landing page ransom tag placement, and reorganized the sidebar into `Command`, `Investigations`, `Labs & Vaults`, and `Dossier` (exposing World Map, Puzzle Series, Code Lab, and Learning Journey).
- **The Omega Project (`/omega`):** Added a 7-chapter interconnected storyline hub (`services/omega_service.py`, `templates/omega/`) linked live to existing cases, puzzles, Snowcrest scene, Code Lab, and Secret Vaults. No DB migrations required; locked chapter fragments are never sent to the client.
- **Interactive Evidence Board upgrade:** Added `Board` / `Timeline` / `Notes` tabs on `templates/investigation/workspace.html`, one-click unlink chips for red-string connections, automatic chronological timeline extraction, embedded DB-backed Field Journal notes and bookmark button, and suspect contradiction status flagging (`UNVERIFIED` → `ALIBI HOLDS` → `CONTRADICTION`).
- **Bureau Relay Terminal (`/terminal`, `Ctrl+Shift+K`):** Added a safe simulated intelligence console (`services/terminal_service.py`) with archive files, live Omega status, and a Caesar-shift hidden dead drop (`OBSIDIAN`) logged to `activity_logs`.
- **Visual & scene overhaul:** Upgraded `services/art.py` portraits (6 hair/hat styles incl. fedora, shading, collars, glasses/beards, archival corner frame) and photo scenes (6 distinct atmospheric compositions). Replaced the uniform snow/lodge canvas in `templates/scene/walkthrough.html` with unique illustrated environments and matching ambient effects per location (snow ONLY on Snowcrest).
- **Redacted Files mode (`/redacted`):** Added 5 classified Bureau memos (`services/redacted_service.py`) with server-side validation, progressive hints, and `activity_logs` persistence.
- **Tests & docs:** Added `tests/test_omega.py`, `tests/test_terminal.py`, and `tests/test_redacted.py`; refreshed `README.md` to reflect v18 and PostgreSQL support.
