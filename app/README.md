# CycleCare --- Backend Development README

**Project status:** Backend foundation running locally\
**Last updated:** 6 December 2026\
**Working directory:** `C:\Users\XYNYDOMEGA\cyclecare\app`

------------------------------------------------------------------------

## Table of contents

1.  [Project overview](#1-project-overview)
2.  [Confirmed architecture](#2-confirmed-architecture)
3.  [Development environment](#3-development-environment)
4.  [Existing project structure](#4-existing-project-structure)
5.  [Intelligent Cycle Tracker (ICT)](#5-intelligent-cycle-tracker-ict)
6.  [Supabase setup and current
    database](#6-supabase-setup-and-current-database)
7.  [What we have completed](#7-what-we-have-completed)
8.  [Current backend implementation](#8-current-backend-implementation)
9.  [Milestones and development
    order](#9-milestones-and-development-order)
10. [Immediate next task: account
    registration](#10-immediate-next-task-account-registration)
11. [How to resume development](#11-how-to-resume-development)
12. [Important development rules](#12-important-development-rules)
13. [TL;DR](#13-tldr)

------------------------------------------------------------------------

## 1. Project overview

CycleCare is being developed with a backend-first architecture.

The backend will receive, process, calculate, store, and return user
data. The frontend will focus on the user interface, display, and
animations.

The current desktop interface is built with Tkinter. It will eventually
communicate with the backend through HTTPS. A future React + TypeScript
frontend will use the same API.

The immediate goal is to connect the existing Intelligent Cycle Tracker
(ICT) to user accounts and persistent online records. Later, CycleCare
may include symptom and vaginal-discharge tracking, medical records,
biomarkers, and a data-science-based prediction feature. Those future
features are not part of the current implementation milestone.

## 2. Confirmed architecture

The selected architecture is:

  -----------------------------------------------------------------------
  Component               Technology              Responsibility
  ----------------------- ----------------------- -----------------------
  Backend                 FastAPI / Python        API, business logic,
                                                  ICT calculations,
                                                  profile management

  Database                Supabase PostgreSQL     Persistent hosted user
                                                  and cycle records

  Authentication          Supabase Auth           Email/password accounts
                                                  and Google sign-in

  Hosting                 Google Cloud Run        Hosts the FastAPI
                                                  backend online

  Current desktop UI      Tkinter                 Local interface that
                                                  will call the backend

  Future web UI           React + TypeScript      Frontend that will call
                                                  the same backend
  -----------------------------------------------------------------------

**Important:** The database and backend are intended to be online. The
local PC is the development environment, not the permanent database
host. We are not replacing the existing Tkinter application with
FastAPI.

The project is intended to start on free tiers where practical.
Free-tier limits and possible costs must be checked before production
deployment; always-on hosting is not guaranteed to be free.

## 3. Development environment

### Working directory

``` powershell
C:\Users\XYNYDOMEGA\cyclecare\app
```

### Correct Python environment

There are two virtual environments:

-   Parent environment: `C:\Users\XYNYDOMEGA\cyclecare\.venv`
-   Intended app environment: `C:\Users\XYNYDOMEGA\cyclecare\app\.venv`

Both exist. Earlier, the terminal was accidentally using the parent
environment even though the prompt displayed `(.venv)`. This caused
package-import confusion.

The correct environment is the **app environment**:

``` powershell
.\.venv\Scripts\Activate.ps1
```

Verify it with:

``` powershell
python -c "import sys; print(sys.executable)"
```

Expected output:

``` text
C:\Users\XYNYDOMEGA\cyclecare\app\.venv\Scripts\python.exe
```

### Installed backend packages

The following packages have been installed in the correct app
environment:

-   FastAPI
-   Uvicorn (with standard extras)
-   Supabase Python client
-   python-dotenv
-   pydantic-settings

Verified versions/locations at the last check:

-   FastAPI: `0.165.2`
-   Supabase package:
    `C:\Users\XYNYDOMEGA\cyclecare\app\.venv\Lib\site-packages\supabase\__init__.py`

To verify again:

``` powershell
python -c "import fastapi, supabase; print('FastAPI:', fastapi.__version__); print('Supabase:', supabase.__file__)"
```

## 4. Existing project structure

The original application includes:

``` text
app/
├── main.py
├── database/
├── gui/
│   ├── cycle_gui.py
│   └── __init__.py
├── intelligent_cycle_tracker/
│   ├── automatic_cycle_tracker/
│   │   └── cycle_calculator.py
│   ├── period_logger/
│   │   ├── cycle_day_calculator.py
│   │   ├── next_phase_estimator.py
│   │   ├── phase_duration_calculator.py
│   │   ├── phase_identifier.py
│   │   └── phase_information_manager.py
│   ├── __init__.py
│   └── ...
├── tests/
├── utils/
├── backend/
│   ├── __init__.py
│   ├── main.py
│   ├── api/
│   │   └── __init__.py
│   ├── core/
│   │   ├── __init__.py
│   │   └── config.py
│   └── services/
│       └── __init__.py
├── .env
└── .gitignore
```

The tree above shows the known structure; additional files may exist.

**Do not overwrite `app/main.py`.** It is the existing Tkinter
application entry point. The backend has its own entry point at
`backend/main.py`.

## 5. Intelligent Cycle Tracker (ICT)

The existing ICT contains logic for cycle records, cycle position, and
phase identification.

Known modules and responsibilities:

-   `automatic_cycle_tracker/cycle_calculator.py`
    -   `CycleRecord` dataclass
    -   `calculate_bleeding_duration(first_day, last_day)`
    -   `create_cycle_record(...)`
    -   `estimate_next_period(first_day, cycle_length)`
-   `period_logger/cycle_day_calculator.py`
    -   `CyclePosition` dataclass
    -   `calculate_cycle_position(last_period_start, cycle_length, today=None)`
    -   `calculate_cycle_day(...)`
-   `period_logger/phase_identifier.py`
    -   `PhaseResult`
    -   `identify_phase(cycle_day, cycle_length, bleeding_duration)`

Some ICT modules are currently empty or unfinished. Do not rewrite the
tracker prematurely. First connect the existing, working calculation
logic to the backend in the planned ICT integration milestone.

### Intended cycle-tracking behaviour

1.  A user initializes their reproductive/cycle profile.
2.  The user records a confirmed period start and, when known, its end.
3.  The backend calculates the current cycle day and estimated phase
    using the latest confirmed period and the current date.
4.  The tracker updates its calculated result when requested; it does
    not need to insert a database row every day.
5.  An estimated next period must never be treated as a confirmed
    period. The user confirms a new period when it actually begins.

The database should preserve confirmed user records. Calculated cycle
day and phase can be computed when requested; daily snapshots are not
necessary unless a later feature specifically requires them.

## 6. Supabase setup and current database

A Supabase project named **CycleCare** has been created.

Project URL:

``` text
https://ocpcvqhkzhrnnhsileyi.supabase.co
```

The `.env` file is located at:

``` text
C:\Users\XYNYDOMEGA\cyclecare\app\.env
```

It contains these configuration entries:

``` env
SUPABASE_URL=...
SUPABASE_PUBLISHABLE_KEY=...
SUPABASE_JWKS_URL=...
```

The actual publishable key is already in the local `.env` file. Do not
copy it into documentation, source control, screenshots, or public
messages. A Supabase secret/service-role key has **not** been added to
this file. Never expose that secret key in the frontend or commit it to
Git.

The JWKS endpoint configured for JWT verification is:

``` text
https://ocpcvqhkzhrnnhsileyi.supabase.co/auth/v1/.well-known/jwks.json
```

### Existing public tables

These four tables were found in the Supabase project:

  --------------------------------------------------------------------------------------
  Table                               Known columns
  ----------------------------------- --------------------------------------------------
  `user_profiles`                     `user_id UUID NOT NULL`, `username TEXT NULL`,
                                      `created_at TIMESTAMPTZ NOT NULL DEFAULT now()`,
                                      `updated_at TIMESTAMPTZ NOT NULL DEFAULT now()`

  `reproductive_profiles`             `id UUID NOT NULL DEFAULT gen_random_uuid()`,
                                      `user_id UUID NOT NULL`, `created_at`,
                                      `updated_at`

  `cycle_settings`                    `id UUID NOT NULL DEFAULT gen_random_uuid()`,
                                      `user_id UUID NOT NULL`,
                                      `cycle_length INTEGER NULL`,
                                      `bleeding_duration INTEGER NULL`, `created_at`,
                                      `updated_at`

  `period_logs`                       `id UUID NOT NULL DEFAULT gen_random_uuid()`,
                                      `user_id UUID NOT NULL`,
                                      `period_start DATE NOT NULL`,
                                      `period_end DATE NULL`, `created_at`, `updated_at`
  --------------------------------------------------------------------------------------

Row Level Security (RLS) was confirmed enabled on all four tables.

The tables already existed. An attempt to create `user_profiles` and
`reproductive_profiles` again returned PostgreSQL error `42P07` because
`user_profiles` already existed. Do not create duplicate tables.

### Important access test result

A test request to read `user_profiles` using the publishable key without
an authenticated user was denied with PostgreSQL error `42501`
(`permission denied for table user_profiles`).

This shows the request reached Supabase but the unauthenticated table
read was blocked. **Do not solve this by granting the `anon` role
unrestricted SELECT access.** The intended account flow authenticates
users and accesses only their own records under appropriate
authorization rules.

A detailed review of foreign keys and RLS policies was deliberately
deferred so development could continue. Revisit the relevant schema
constraints and policies when implementing authenticated profile
creation and user-data access. Do not assume that all relationships and
policies have already been verified.

## 7. What we have completed

### Completed setup tasks

-   [x] Confirmed the overall architecture: FastAPI + Supabase + Google
    Cloud Run.
-   [x] Created the CycleCare Supabase project.
-   [x] Located the existing profile, cycle-settings, and period-log
    tables.
-   [x] Confirmed RLS is enabled on the four known tables.
-   [x] Created the backend directory structure.
-   [x] Created the local `.env` configuration file.
-   [x] Added `.env` and `.venv/` to `.gitignore` (entries may be
    duplicated; clean them up later if desired).
-   [x] Created `backend/core/config.py`.
-   [x] Corrected the Python virtual-environment selection.
-   [x] Installed and verified FastAPI, Uvicorn, Supabase, and
    configuration dependencies in `app\.venv`.
-   [x] Created a separate FastAPI entry point at `backend/main.py`.
-   [x] Started the FastAPI development server successfully.
-   [x] Verified the root endpoint returns a successful response.
-   [x] Verified the health endpoint returns `{"status":"healthy"}`.

### Files created

#### `backend/core/config.py`

This file loads configuration from the project `.env` file using
`pydantic-settings`.

Its current implementation:

``` python
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    SUPABASE_URL: str
    SUPABASE_PUBLISHABLE_KEY: str
    SUPABASE_JWKS_URL: str

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()
```

#### `backend/main.py`

This is the separate FastAPI application. It currently defines:

-   `GET /` --- returns `{"message":"CycleCare API is running"}`
-   `GET /health` --- returns `{"status":"healthy"}`

The existing Tkinter `main.py` was not changed.

## 8. Current backend implementation

The backend server was started from the `app` directory using:

``` powershell
python -m uvicorn backend.main:app --reload
```

Successful startup output included:

``` text
Uvicorn running on http://127.0.0.1:8000
Application startup complete.
```

The following endpoints were tested:

  URL                              Result
  -------------------------------- ------------------------------------------
  `http://127.0.0.1:8000/`         `{"message":"CycleCare API is running"}`
  `http://127.0.0.1:8000/health`   `{"status":"healthy"}`
  `http://127.0.0.1:8000/docs`     FastAPI interactive API documentation

An initial `/health` request accidentally included extra characters in
the URL and returned 404. The exact `/health` URL then returned the
expected healthy response. Browser requests for `/favicon.ico` returned
404; this is harmless and does not indicate a backend failure.

**Current status:** The local API foundation works. Account
registration, login, JWT validation, and authenticated data endpoints
have not yet been implemented.

## 9. Milestones and development order

Keep these six milestones in this order:

### Milestone 1 --- User Account System

Build the account and authentication foundation:

-   Register using username, email, and password.
-   Support Google sign-in.
-   Generate/use a unique internal user ID.
-   Log in with email and password.
-   Support the requested username-based login experience through a
    secure design.
-   Verify authenticated identity on protected API requests.
-   Retrieve and update account/profile information.

Supabase Auth should handle passwords and Google identity. CycleCare
must not store plaintext passwords or Google passwords.

Supabase's standard email/password authentication is email-based. If the
product accepts username login, implement a secure username-to-account
lookup on the backend. Do not expose email mappings or create an
account-enumeration vulnerability.

### Milestone 2 --- Persistent Database and User Records

Connect authenticated accounts to persistent records:

-   Ensure each user's records are linked to the authenticated Supabase
    user ID.
-   Persist user profile and cycle records.
-   Retrieve records after logout and login.
-   Update records without creating accidental duplicates.
-   Ensure one user cannot access another user's records.

The backend must derive the user ID from the verified authentication
token, not trust a user ID supplied by the frontend.

### Milestone 3 --- Reproductive Profile Initialization and Management

Create and manage the user's reproductive profile:

-   Initialize a reproductive profile for a new account.
-   Save cycle length and typical bleeding duration when provided.
-   Allow the user to update their profile.
-   Handle incomplete profiles without inventing missing information.

The existing `reproductive_profiles` and `cycle_settings` tables are
intended for this data. Confirm their constraints and relationships when
implementing this milestone.

### Milestone 4 --- ICT Integration with the Account

Connect the existing Intelligent Cycle Tracker to the backend:

-   Read the user's confirmed period history and cycle settings.
-   Call the existing calculation modules.
-   Return the current cycle day and estimated phase.
-   Keep estimates distinct from confirmed user logs.
-   Keep the tracker logic in the backend rather than duplicating it in
    the UI.

### Milestone 5 --- Automatic Daily Cycle Tracking

Make the tracker calculate the current cycle position automatically
based on the date:

-   Use the latest confirmed period start.
-   Calculate the current cycle day and estimated phase when requested.
-   Recalculate as dates change.
-   Do not create a new period log merely because a new day has arrived.
-   Ask the user to confirm a new period when it begins.

### Milestone 6 --- Profile Summaries and Dashboard Data Interface

Create backend endpoints that return the information the frontend needs:

-   Account/profile information.
-   Cycle settings.
-   Latest confirmed period.
-   Current calculated cycle day and phase.
-   Next-period estimate, clearly marked as an estimate.
-   Relevant history and summary data.

The frontend should receive structured API responses and focus on
presentation, UI, and animations.

### Later, outside the six current milestones

Potential future modules include symptom tracking, vaginal-discharge
observations, medical records, biomarkers, and a prediction/explanation
system. These require a separate design and validation process. Do not
treat a future model's output as a confirmed diagnosis; clinical
validation, representative data, uncertainty handling, privacy
protections, and qualified clinical input will be essential.

## 10. Immediate next task: account registration

**This is the next development task when work resumes.**

The first implementation step is to add a registration request schema
and a registration endpoint to the FastAPI backend.

The intended flow:

1.  The frontend sends a username, email, and password to the backend
    over HTTPS.
2.  FastAPI validates the request.
3.  The backend calls Supabase Auth to create the account.
4.  Supabase Auth securely handles the password and returns the account
    identity.
5.  CycleCare uses the Supabase user ID to associate the account with
    the CycleCare profile records.
6.  The API returns a safe response. It must never return or log the
    submitted password.

Before writing the database-creation part of registration, inspect only
the relevant existing table constraints, foreign keys, and policies
needed to decide how profile rows are created. The broader security
review was deferred, not permanently cancelled.

A database trigger on `auth.users` may be an appropriate way to create
the profile rows reliably, including when email confirmation is enabled
and signup does not return an authenticated session. Evaluate that
approach against the existing schema before implementing it. Do not
assume the trigger or foreign keys already exist.

After registration, test the flow in FastAPI `/docs` using a test
account. Check Supabase Auth for the new user and confirm the
corresponding profile records are created as intended.

Then continue with login, token verification, and protected profile
endpoints.

## 11. How to resume development

### Step 1 --- Open PowerShell in the app directory

``` powershell
cd C:\Users\XYNYDOMEGA\cyclecare\app
```

### Step 2 --- Activate the correct virtual environment

``` powershell
.\.venv\Scripts\Activate.ps1
```

### Step 3 --- Verify the Python path

``` powershell
python -c "import sys; print(sys.executable)"
```

It must show:

``` text
C:\Users\XYNYDOMEGA\cyclecare\app\.venv\Scripts\python.exe
```

If it shows `C:\Users\XYNYDOMEGA\cyclecare\.venv\...`, the wrong
environment is active. Activate the app environment again.

### Step 4 --- Start the API

``` powershell
python -m uvicorn backend.main:app --reload
```

### Step 5 --- Open the API documentation

``` text
http://127.0.0.1:8000/docs
```

Health check:

``` text
http://127.0.0.1:8000/health
```

Keep the server terminal open while testing. Stop the server with
`CTRL + C`.

## 12. Important development rules

1.  **Do not overwrite `app/main.py`.** It is the Tkinter entry point.
    The API entry point is `backend/main.py`.
2.  **Use the app virtual environment.** Its Python path must contain
    `cyclecare\app\.venv`.
3.  **Keep secrets out of source control.** `.env` must remain ignored
    by Git. Never expose a Supabase secret/service-role key in frontend
    code, public messages, or committed files.
4.  **Do not grant unrestricted anonymous access to user tables** just
    to make an unauthenticated test query work.
5.  **Authenticate before accessing private user records.** Use the
    verified Supabase user identity to scope database operations.
6.  **Do not trust a frontend-supplied user ID** to decide whose data is
    being read or changed.
7.  **Preserve confirmed-versus-estimated cycle data.** An estimated
    period is not a confirmed period.
8.  **Keep the existing ICT logic where possible.** Integrate and test
    it rather than rewriting working calculations without a reason.
9.  **Keep the backend modular.** Authentication, profiles, cycle
    records, ICT calculations, and future prediction services should
    remain separable.
10. **Work in small, testable steps.** Create a component, run it,
    inspect the result, and then proceed.
11. **Prefer complete PowerShell commands for file creation** so changes
    can be applied consistently without requiring manual editor work.
12. **Do not claim production readiness yet.** The current server is
    local development only. Cloud Run deployment, production
    configuration, and a complete authorization review remain future
    work.

## 13. TL;DR

CycleCare's backend foundation is now working.

-   Architecture confirmed: **FastAPI + Supabase PostgreSQL + Supabase
    Auth + Google Cloud Run**.
-   Supabase project created and four existing tables identified.
-   Backend folder structure and `.env` configuration created.
-   Correct Python environment fixed: `app\.venv`.
-   FastAPI, Uvicorn, Supabase, and configuration packages installed in
    that environment.
-   `backend/core/config.py` created to load environment settings.
-   `backend/main.py` created separately from the Tkinter application.
-   Local API starts successfully and both `/` and `/health` have been
    tested.
-   The existing Tkinter application remains untouched.
-   Detailed RLS/foreign-key review was deferred; do not open anonymous
    access to private tables.

**Next task:** stop the local server when finished with the break. When
resuming, activate `app\.venv`, start Uvicorn, and implement **Milestone
1: Supabase account registration**. First inspect only the existing
schema details needed to create user profile records safely. Then test
registration through `/docs`.

**Current milestone position:** Backend foundation completed; User
Account System not yet implemented.
