# HealthWallet — Version 1 (Basic)

This is the **Basic** version of HealthWallet, one half of a matched pair
used for a comparative usability study (see the companion package,
**HealthWallet — Version 2 (Enhanced)**). Both versions are generated from
one identical shared codebase; this package has the Basic configuration
pre-selected as its default so it runs correctly with no setup beyond the
steps below. See "How this relates to Version 2" at the bottom for details.

## What's included in this version

Core functionality only, with no usability-enhancing features layered on
top:

- Login, Dashboard, Medical History, Medications, Appointments (with
  provider), Allergies — full add / edit / delete for every record type.
- Test Results — a read-only, pre-seeded list of lab/diagnostic results
  (Normal / Abnormal), since these come from a clinician rather than being
  entered by the patient. No add/edit UI and no search or filter controls.
- No global search, no dashboard shortcut buttons, no inline quick-add.
- No summary cards, no colour status badges, no progress indicator.
- Saving is silent (the new item simply appears in the list — no
  confirmation banner).
- Deleting is immediate on a single click — no confirmation step and no
  Undo.
- Form validation is server-side only (errors appear after submitting and
  the page reloading, not before).

## Setup

```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py runserver 8000
```

Open **http://127.0.0.1:8000/**

## Demo login

- **Username:** `testuser`
- **Password:** `Testpass123!`

The database is already migrated and seeded with fictional demo data
(a Lisinopril prescription and an appointment with "Dr Smith" on
15 November, matching Tasks T1/T2 of the study protocol). If you need to
reset it back to that starting state at any point:

```bash
python manage.py seed_data
```

This deletes and recreates that user's records — safe to re-run between
participant sessions.

## How this relates to Version 2

This package and the companion "Version 2 (Enhanced)" package are two
snapshots of the exact same Django codebase, differing only in which
feature flags are switched on in `healthwallet/settings.py`
(`FEATURES` dict). Nothing about the underlying models, forms, views, or
core templates differs between them — see `records/views.py` and
`templates/records/` for how each Enhanced-only element is wrapped in a
`{% if FEATURES.x %}` check. This matched-baseline approach is what allows
any usability difference measured between the two versions to be
attributed to the specific features under test, rather than to unrelated
implementation differences.

This is a research prototype for a controlled usability study, not a
production system: it stores no real patient data, and the Django
development server is used deliberately rather than a production
WSGI/ASGI server.
