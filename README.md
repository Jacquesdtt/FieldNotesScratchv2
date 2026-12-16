# Fieldnotes

A personal engineering workbench for developing independent judgement. Use it to investigate questions with public material, invented data and your own experiments. Records live in SQLite on your computer. The core workflow runs locally without an AI service.

## Run locally

Run these commands from the project directory in PowerShell.

```powershell
uv sync
uv run python -m app
```

Open [Fieldnotes](http://127.0.0.1:8767). Press **Ctrl+C** in the terminal to stop it. If the port is in use, pass `--port 8768` and use that port in your browser. The first launch creates `data/fieldnotes.sqlite3` and applies the database migrations.

## Practise a question

1. Use **Quick capture** for a question you can explore independently. Open its saved entry and choose **Start an investigation**. The Workbench links back to the original entry.
2. In Guided or Structured mode, use **Practise the question** to record a prediction, the test results and what you learnt. Use invented data or a public example. If you desk-checked on paper, add the notebook and page.
3. From a verification or reflection entry, choose **Review what I learned**. Record what the example demonstrates, what still needs practice and what you would try with one assumption changed. The review links to the original evidence and offers **Record a new prediction** when the evidence points to one investigation.

Open the fictional pipeline investigation from **Today** or **Workbench** for a worked example. Group related investigations under **Projects** when they share a personal experiment or public project. Press **Ctrl+K** to search or **Ctrl+Enter** to save from a capture editor.

## Assess an opportunity

Choose **Assess an opportunity** in Toolkit or Workbench. The four tools also appear in search.

- **Assessment** covers the problem, the cost of doing nothing, measurable value, the simplest solution, costs, alternatives and verification. Under question 1, expand **Understand the business before proposing technology** for six questions about the organisation’s commercial model. Under question 3, expand **Explore eight sources of value** for examples or **Identify opportunities for leverage** to assess frequency, reach, criticality, scalability and reusability.
- **Decision framework** helps you decide whether to eliminate, simplify or automate a task. Record the constraint and the smallest experiment that would justify further work.
- **Value–effort matrix** compares ideas using high or low business value and implementation effort. Select an idea to reclassify it. Only added ideas appear in saved entries.
- **ROI calculator** estimates recovered capacity over 48 working weeks. Net annual hours deduct 12 months of maintenance. First-year net value deducts development hours as well, then multiplies by the hourly rate. Payback in months equals 12 times development hours divided by positive net annual hours. These estimates assume that all saved time can be reused.

Each tool keeps one working draft in this browser. **Save to Logbook** creates a separate Decision entry that you can edit, export or use to start an investigation. When saving an assessment, choose a **Project** to include the entry in its history or leave **No project** selected for a one-off assessment. **Copy text** copies the current result. Clearing a tool leaves saved entries intact. JavaScript is required for the interactive tools.

## Instrument handbook

Open **Toolkit** to browse the handbook or find a card through search. To extend the handbook, copy [The Debugger](app/techniques/debugger.md) into a new Markdown file in `app/techniques`. Give it the next unused handbook number and set the question in the opening comment to match a Toolkit filter. Link associated cards by their Markdown filenames. The `## Template` section is optional. Restart Fieldnotes to load changes.

## Personal calendar setup

Calendar is optional. Use a Google Cloud project with the Calendar API enabled, set up an OAuth consent screen and create a **Web application** OAuth client. Add the Google account you will use as a test user if the consent screen is in testing. Register `http://127.0.0.1:8767/calendar/callback` as an authorised redirect URI. Use the same scheme, host and port when opening Fieldnotes or the callback will have a different browser session. [Google OAuth setup](https://developers.google.com/identity/protocols/oauth2/web-server)

Set these variables in the terminal that starts Fieldnotes. The values shown are placeholders.

```powershell
$env:FIELDNOTES_GOOGLE_CLIENT_ID = 'your-client-id'
$env:FIELDNOTES_GOOGLE_CLIENT_SECRET = 'your-client-secret'
uv run python -m app
```

Set `FIELDNOTES_GOOGLE_REDIRECT_URI` too if you change the port. In Fieldnotes, open **Calendar settings** and connect a personal account. Fieldnotes asks for read access to your calendar list and events. Today and Week start with zero calendars selected and fetch events after you save a selection. The connection and selection live in the server process and reset when it stops. Linking a commitment to a note saves its display title and a provider-derived identifier. [Calendar API scopes](https://developers.google.com/workspace/calendar/api/auth)

## Back up and recover

Use **Export records** in Fieldnotes for readable Markdown and structured JSON. Both include saved documents, relationships, dates and edit history. The JSON is for portability. To restore the app itself, back up the SQLite file.

1. Stop Fieldnotes and copy `data/fieldnotes.sqlite3` to a backup location. Drafts held by the browser are excluded, so save them first.
2. To recover, stop the app and move the current database aside.
3. Copy the backup to `data/fieldnotes.sqlite3` and start Fieldnotes. Open a known entry and confirm its links and evidence still work.

Set `FIELDNOTES_DB` to a different path to open a separate notebook or test a backup. Paths supplied as relative are resolved from the working directory.

## Hosted notebook

On Vercel, Fieldnotes uses the production project's Neon Postgres database. Enable Vercel Authentication for **All Deployments** and connect a dedicated Postgres database that provides `DATABASE_URL` before deploying. Start-up applies schema migrations to the hosted database.

The hosted workspace and local SQLite notebook have separate records. Exports are available in both workspaces. Google Calendar is available in the local workspace.

## Data handling

When run locally, Fieldnotes listens on IPv4 loopback and saves engineering records to SQLite. Anyone with access to the database file, exports or browser profile can read the corresponding records or drafts. The hosted deployment uses Vercel Authentication to grant access to the shared hosted notebook. Keep employer and client material within approved systems. A note's linked calendar title is part of its saved record and appears in exports.

## Development

```powershell
uv run pytest
uv run ruff check app tests migrations
uv run ruff format --check app tests migrations
```

To run the calculator tests with Node.js 22.7 or later, use `node --test tests/roi.test.mjs`. The application itself runs without Node.js.

- [Product specification](docs/PRODUCT.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Interaction design](docs/UX_HCI.md)
- [Design decisions](docs/DECISIONS.md)
- [Roadmap](docs/ROADMAP.md)
