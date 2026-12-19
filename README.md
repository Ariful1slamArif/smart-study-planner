# Smart Study Planner

![Tests](https://github.com/Ariful1slamArif/smart-study-planner/actions/workflows/tests.yml/badge.svg)

A polished, mobile-friendly FastAPI portfolio project that turns a subject, available daily study time, and deadline into a clear suggested study schedule.

> **Important:** Plans are suggestions only. They are not guarantees of results or learning outcomes.

## Screenshots

![Generated 10-day study plan](docs/screenshots/generated-plan.png)

<img src="docs/screenshots/mobile.png" alt="Mobile layout" width="300">

## Features

- Responsive browser interface for desktop and phones
- Subject, study-time, and deadline form
- Structured plan shown on a visual timeline
- REST API endpoint at `POST /api/plan`
- FastAPI request validation and useful HTTP errors
- Automatic Swagger docs at `/docs` and ReDoc at `/redoc`
- No paid services, API keys, datasets, or accounts required locally

## Example inputs

| Field | Example |
|---|---|
| Subject | Data Structures |
| Daily study time | 90 minutes |
| Deadline | 7 days from today |

Example API request:

```json
{
  "subject": "Data Structures",
  "available_minutes": 90,
  "deadline": "2026-12-07"
}
```

A typical response contains the subject, deadline, number of days remaining, suggested sessions, and the plan disclaimer.

## Project structure

```text
smart-study-planner/
├── app/
│   ├── main.py
│   ├── static/
│   │   ├── app.js
│   │   └── styles.css
│   └── templates/
│       └── index.html
├── docs/
├── examples/
├── tests/
│   └── test_app.py
├── .gitignore
├── README.md
├── render.yaml
├── requirements.txt
└── run.ps1
```

## Run on Windows

Open **PowerShell** in VS Code and enter:

```powershell
git clone https://github.com/Ariful1slamArif/smart-study-planner.git
cd smart-study-planner
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

If PowerShell prevents activation, run this once:

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

Then activate the environment again.

Open:

- Website: http://127.0.0.1:8000
- Swagger: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

Stop the server with `Ctrl+C`. To start it later, activate `.venv` and run `run.ps1`:

```powershell
.\.venv\Scripts\Activate.ps1
.\run.ps1
```

## Run with Docker

Build the image and start a container:

```powershell
docker build -t smart-study-planner .
docker run -p 8000:8000 smart-study-planner
```

Then open http://localhost:8000 and the API docs at http://localhost:8000/docs.

## API example

PowerShell:

```powershell
Invoke-RestMethod `
  -Uri "http://127.0.0.1:8000/api/plan" `
  -Method Post `
  -ContentType "application/json" `
  -Body '{"subject":"Data Structures","available_minutes":90,"deadline":"2026-12-07"}'
```

The VS Code REST examples are in `examples/api-request.http`. The browser interface sends the same data to `POST /plan` and displays the result.

## Validation

- Subject: 2 to 80 characters
- Available time: 15 to 480 minutes
- Deadline: today or up to 90 days ahead
- Invalid values return HTTP 422 or 400 with a clear JSON message from the API (the web form shows it inline)

## How the plan is built

The planner creates one session for every day from today to the deadline:

- First ~40% of days: **Foundation** and **Deep work** (learn the material)
- Next ~40%: **Practice** and **Mixed practice** (apply it)
- Remaining days: **Revision** (fix weak areas)
- Every 4th day is a lighter **Active recall** session (60% of your daily time) to space out repetition
- The deadline day is a timed **Final rehearsal**

## Run tests

```powershell
.\.venv\Scripts\Activate.ps1
python -m pytest -v
```

Tests cover homepage rendering, plan creation, past-deadline rejection, and available-time validation.

## Skills demonstrated

- Python and FastAPI backend development
- REST API design and JSON responses
- Pydantic validation and clear error handling
- Server-rendered templates with Jinja2
- Responsive HTML, CSS, and JavaScript
- Automated pytest testing
- Environment setup and dependency management
- Portfolio documentation and deployment preparation

## Deployment recommendation

**Render** is the current practical recommendation for this project. A public GitHub repository, no database, and no paid service are required for a basic portfolio deployment. Render uses the included `render.yaml` and documentation provided below.

Free tiers and service limits can change. Before deployment, review Render's current pricing and the sleep/spin-down behavior of free web services.

### Publish steps before deployment

1. Sign in to Render only after you choose to deploy.
2. Choose **New > Blueprint** and connect the GitHub repository.
3. Accept the service named `smart-study-planner`.
4. Wait for the build and health startup.
5. Open the generated `*.onrender.com` URL.

No credentials or secrets are needed for this implementation.

### Render configuration

The included `render.yaml` defines:

- Python web runtime
- `pip install -r requirements.txt` build command
- Uvicorn start command on Render's `$PORT`

If deploying manually instead of with the Blueprint, use:

- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

## Safety and scope

The scheduler uses a simple deterministic planning rule. It does not use machine-learning inference, guarantee outcomes, collect private information, or require external data sources.
