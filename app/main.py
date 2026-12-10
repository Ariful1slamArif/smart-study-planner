from datetime import date, timedelta

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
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


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse(request, "index.html", {"values": {}, "error": None})


MAX_PLAN_DAYS = 90

# (focus, action) for each phase of the plan.
LEARN = [
    ("Foundation", "Review core concepts and define key terms in your own words."),
    ("Deep work", "Study the hardest topic in depth and write correction notes."),
]
PRACTICE = [
    ("Practice", "Complete exercises or practice questions without notes."),
    ("Mixed practice", "Mix questions from different topics and check every answer."),
]
REVIEW = ("Active recall", "Close your notes, write down what you remember, then fill the gaps.")
REVISE = ("Revision", "Revisit your weak areas and redo questions you got wrong.")
FINAL = ("Final rehearsal", "Do a timed self-test under exam conditions and review mistakes.")


def build_sessions(subject_minutes: int, start: date, deadline: date) -> list[StudySession]:
    """Spread one session per day from today until the deadline.

    The first ~40% of days focus on learning, the next ~40% on practice, and
    the rest on revision, with the deadline day reserved for a final rehearsal.
    Every 4th day is a lighter recall session to space out repetition.
    """
    total_days = (deadline - start).days + 1
    daily = min(subject_minutes, 180)
    sessions: list[StudySession] = []

    for index in range(total_days):
        day = start + timedelta(days=index)
        progress = index / max(total_days - 1, 1)
        minutes = daily

        if index == total_days - 1 and total_days > 1:
            focus, action = FINAL
        elif total_days > 3 and index % 4 == 3:
            focus, action = REVIEW
            minutes = max(15, round(daily * 0.6))
        elif progress < 0.4:
            focus, action = LEARN[index % len(LEARN)]
        elif progress < 0.8:
            focus, action = PRACTICE[index % len(PRACTICE)]
        else:
            focus, action = REVISE

        sessions.append(
            StudySession(day=day.isoformat(), focus=focus, duration_minutes=minutes, action=action)
        )
    return sessions


@app.post("/api/plan", response_model=PlanResponse, responses={400: {"description": "Invalid deadline"}})
def create_plan(payload: PlanRequest):
    today = date.today()
    if payload.deadline < today:
        raise HTTPException(status_code=400, detail="Deadline must be today or a future date.")
    if (payload.deadline - today).days > MAX_PLAN_DAYS:
        raise HTTPException(
            status_code=400,
            detail=f"Choose a deadline within {MAX_PLAN_DAYS} days so the plan stays practical.",
        )

    return PlanResponse(
        subject=payload.subject,
        deadline=payload.deadline,
        available_minutes=payload.available_minutes,
        days_until_deadline=max((payload.deadline - today).days, 1),
        sessions=build_sessions(payload.available_minutes, today, payload.deadline),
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
    except HTTPException as exc:
        return templates.TemplateResponse(
            request,
            "index.html",
            {"values": form, "error": exc.detail},
            status_code=exc.status_code,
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
