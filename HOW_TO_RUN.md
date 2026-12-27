# EnigmaVerse: run, test, and deploy

## Quick start on Windows (recommended)
1. Unzip `enigmaverse_v6.zip`. Open the `enigmaverse_fixed` folder.
2. In the address bar of the folder, type `powershell` and press Enter.
3. Run:

       powershell -ExecutionPolicy Bypass -File .\windows_setup.ps1

4. Wait for `36 passed`, then open http://127.0.0.1:5000 in your browser.
5. Log in or register. You land on the **Choose Your Path** screen.

The script makes its own virtual environment and never needs activation, so it avoids the PowerShell execution-policy problem.

## 1. Run it on your computer
Requirements: Python 3.11+ (3.12 works too).

    cd enigmaverse_fixed
    python -m venv .venv
    source .venv/bin/activate          # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env               # then edit SECRET_KEY if you like
    python app.py

Open http://127.0.0.1:5000 in your browser. The first run creates `instance/enigmaverse.db` and seeds all cases, puzzles, and the vault.

To make an admin account:

    python scripts/create_admin.py

## 2. Run the tests
    python -m pytest -v

You should see **36 passed**. If any fail, copy the error and send it to me.

## 3. Check the fixes by hand
- Log in, open a vault stage, and view the page source. The digit and the stage note should NOT appear until you solve that stage.
- Try 5 wrong passwords for one username. You'll be blocked for 5 minutes from that network. Another network can still log in.
- Run with `FLASK_ENV=production` and no SECRET_KEY set. The app should refuse to start with a clear error.

## 4. Put it live on Vercel (your existing project)
1. Push the updated code to GitHub. Your repo already exists, so commit these files to a new branch first and open a pull request so you can review it. Don't push straight to main.
2. In the Vercel dashboard, open the project, go to Settings, then Environment Variables.
3. Add `SECRET_KEY` with a long random value (run `python -c "import secrets; print(secrets.token_hex(32))"` to generate one). Add `FLASK_ENV=production`.
4. Redeploy. Vercel detects Flask from `app.py` and installs `requirements.txt`.

IMPORTANT: on Vercel the database lives in `/tmp`, so user accounts and progress can disappear when the server restarts. This is the biggest thing still to fix. Until the Postgres move is done, treat the live site as a demo, not a place to store real user accounts.

## 5. Database
- On your computer the app uses SQLite (the `instance/` folder). You don't need to set anything.
- On Vercel, set `DATABASE_URL` to your Neon connection string. The app then uses PostgreSQL, so accounts and progress persist.
- To run the tests against PostgreSQL, set `DATABASE_URL` first. Otherwise the tests use SQLite.
Move to Postgres (Neon or Supabase both have free tiers). Ask me and I'll write that migration next.
