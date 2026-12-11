# Architecture

Fieldnotes uses FastAPI and Jinja templates to render records, along with local CSS and JavaScript. Form submissions redirect after the database transaction commits. The local server runs on loopback with SQLite. The Vercel deployment requires Vercel Authentication for all URLs and a separate Postgres database. The Google Calendar connection remains local because its settings and credentials are held in one process.

| Area | Location |
| --- | --- |
| HTTP routes and views | `app/routes.py`, `app/library_routes.py`, `app/web.py`, `app/templates` |
| Domain and form validation | `app/domain.py`, `app/forms.py`, `app/retrieval.py` |
| Storage and schema history | `app/models.py`, `app/db.py`, `migrations/versions` |
| Toolkit and exports | `app/techniques`, `app/toolkit.py`, `app/exports.py` |
| Optional calendar connector | `app/calendar.py`, `app/calendar_routes.py` |

An entry linked to an investigation inherits its project through that investigation. Moving the investigation updates the effective project of its entries. Standalone entries can carry a direct project link. A standalone entry that starts an investigation keeps a separate reference to that investigation, preserving the original entry's project and content. Both databases enforce foreign keys. Reviews reference logbook entries through a join table. Project histories combine investigation openings with logbook activity. Revising a hypothesis creates a new entry with a link to the earlier one. Editing an entry saves the previous version.

Activity days and week boundaries use Europe/London, with weeks starting on Monday. Timestamped records store UTC and render in London time. Search matches words across record fields after relevant filters. Local assets, HTML escaping, a loopback host allowlist, request-size checks, same-site CSRF tokens and a content security policy provide the app's browser boundary.

Schema upgrades run at startup through Alembic. In Postgres, a transaction-scoped advisory lock serializes schema upgrades across concurrent instances. Add subsequent migrations under `migrations/versions` when changing the schema and test with a copy of existing data before applying a nontrivial upgrade.
