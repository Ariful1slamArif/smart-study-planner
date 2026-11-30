from datetime import date

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, ConfigDict, Field, field_validator

app = FastAPI(
    title="Smart Study Planner",
    description="Creates practical study-plan suggestions from a subject, study time, and deadline.",
    version="1.0.0",
)

app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")


class PlanRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    subject: str = Field(min_length=2, max_length=80)
    available_minutes: int = Field(ge=15, le=480)
    deadline: date

    @field_validator("subject")
    @classmethod
    def subject_must_not_be_blank(cls, value: str) -> str:
        if not value:
            raise ValueError("Subject cannot be blank.")
        return value


class StudySession(BaseModel):
    day: str
    focus: str
    duration_minutes: int
    action: str


class PlanResponse(BaseModel):
    subject: str
    deadline: date
    available_minutes: int
    days_until_deadline: int
    sessions: list[StudySession]
    disclaimer: str


@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    return templates.TemplateResponse(
        request,
        "index.html",
        {"error": str(exc), "values": {}},
        status_code=400,
    )


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse(request, "index.html", {"values": {}, "error": None})


@app.post("/api/plan", response_model=PlanResponse)
def create_plan(payload: PlanRequest):
    today = date.today()
    if payload.deadline < today:
        raise ValueError("Deadline must be today or a future date.")

    days = max((payload.deadline - today).days, 1)

    if days <= 3:
        session_templates = [
            ("Review", "Review the main concepts and create a one-page summary."),
            ("Practice", "Complete a focused set of practice questions or exercises."),
            ("Final check", "Revisit weak areas and do a timed self-check."),
        ]
    else:
        session_templates = [
            ("Foundation", "Review core concepts and define key terms."),
            ("Practice", "Complete exercises or practice questions without notes."),
            ("Deep work", "Study the hardest topics and make correction notes."),
            ("Mixed review", "Combine a short recall session with mixed practice."),
            ("Final rehearsal", "Use a timed practice session and review mistakes."),
        ]

    count = min(len(session_templates), max(1, days))
    sessions = []

    for index in range(count):
        focus, action = session_templates[index]
        session_day = today.fromordinal(today.toordinal() + index)
        sessions.append(
            StudySession(
                day=session_day.isoformat(),
                focus=focus,
                duration_minutes=min(payload.available_minutes, 180),
                action=action,
            )
        )

    return PlanResponse(
        subject=payload.subject,
        deadline=payload.deadline,
        available_minutes=payload.available_minutes,
        days_until_deadline=days,
        sessions=sessions,
        disclaimer="This is a suggested study plan, not a guarantee of results or learning outcomes.",
    )


@app.post("/plan", response_class=HTMLResponse)
async def create_plan_page(request: Request):
    form = await request.form()

    try:
        payload = PlanRequest(
            subject=str(form.get("subject", "")),
            available_minutes=int(str(form.get("available_minutes", ""))),
            deadline=str(form.get("deadline", "")),
        )
        plan = create_plan(payload)
        return templates.TemplateResponse(
            request,
            "index.html",
            {"values": form, "error": None, "plan": plan},
        )
    except (ValueError, TypeError) as exc:
        return templates.TemplateResponse(
            request,
            "index.html",
            {"values": form, "error": _friendly_error(exc)},
            status_code=400,
        )


def _friendly_error(exc: Exception) -> str:
    message = str(exc)
    if "valid date" in message:
        return "Enter a valid deadline date."
    if "valid integer" in message:
        return "Available study time must be a whole number of minutes."
    return message
