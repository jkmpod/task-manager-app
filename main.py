from datetime import date
from fastapi import FastAPI, Request, Depends, Form, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy import func

from models import Task, get_db, init_db

app = FastAPI(title="Course Task Manager")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


# ─── Startup ───────────────────────────────────────────────────────────────────

@app.on_event("startup")
def on_startup():
    init_db()


# ─── Pages ─────────────────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    """Serve the shell page. The main content area is empty — HTMX fills it."""
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"weeks": range(1, 17)},
    )


# ─── Task List (HTML fragment) ─────────────────────────────────────────────────

@app.get("/tasks", response_class=HTMLResponse)
def get_tasks(
    request: Request,
    search: str = "",
    category: str = "",
    status: str = "",
    week: int = 0,
    db: Session = Depends(get_db),
):
    """
    Return filtered task rows as an HTML fragment.

    Query parameters (all optional, combinable):
      - search: filter by title (case-insensitive contains)
      - category: one of assignment, quiz, end_term, activity, personal
      - status: one of pending, in_progress, completed
      - week: week number (1-16)
    """
    query = db.query(Task)

    if search:
        query = query.filter(Task.title.ilike(f"%{search}%"))
    if category:
        query = query.filter(Task.category == category)
    if status:
        query = query.filter(Task.status == status)
    if week:
        query = query.filter(Task.week_number == week)

    tasks = query.order_by(Task.week_number, Task.due_date).all()

    return templates.TemplateResponse(
        request=request,
        name="partials/task_list.html",
        context={"tasks": tasks},
    )


# ─── Single Task (HTML fragment) ──────────────────────────────────────────────

@app.get("/tasks/{task_id}", response_class=HTMLResponse)
def get_task(request: Request, task_id: int, db: Session = Depends(get_db)):
    """Return a single task row fragment."""
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    return templates.TemplateResponse(
        request=request,
        name="partials/task_row.html",
        context={"task": task},
    )


# ─── Create Personal Task ─────────────────────────────────────────────────────

@app.post("/tasks", response_class=HTMLResponse)
def create_task(
    request: Request,
    title: str = Form(...),
    description: str = Form(""),
    week_number: int = Form(...),
    due_date: str = Form(...),  # expects YYYY-MM-DD
    priority: str = Form("medium"),
    db: Session = Depends(get_db),
):
    """
    Create a personal task. Returns the new task row as an HTML fragment.
    Only personal tasks can be created through this endpoint.
    """
    task = Task(
        title=title,
        description=description,
        category="personal",
        module_number=None,
        week_number=week_number,
        due_date=date.fromisoformat(due_date),
        status="pending",
        priority=priority,
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    return templates.TemplateResponse(
        request=request,
        name="partials/task_row.html",
        context={"task": task},
    )


# ─── Update Task Status ───────────────────────────────────────────────────────

@app.put("/tasks/{task_id}/status", response_class=HTMLResponse)
def update_task_status(
    request: Request,
    task_id: int,
    status: str = Form(...),
    db: Session = Depends(get_db),
):
    """
    Update a task's status. Returns the updated task row fragment.
    Valid statuses: pending, in_progress, completed
    """
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    if status not in ("pending", "in_progress", "completed"):
        raise HTTPException(status_code=400, detail="Invalid status")

    task.status = status
    db.commit()
    db.refresh(task)

    return templates.TemplateResponse(
        request=request,
        name="partials/task_row.html",
        context={"task": task},
    )


# ─── Delete Personal Task ─────────────────────────────────────────────────────

@app.delete("/tasks/{task_id}", response_class=HTMLResponse)
def delete_task(
    request: Request,
    task_id: int,
    db: Session = Depends(get_db),
):
    """
    Delete a personal task. Course tasks (assignment, quiz, end_term, activity)
    cannot be deleted — returns 403.

    On success, returns an empty response so HTMX can remove the row from the DOM.
    """
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    if task.category != "personal":
        raise HTTPException(
            status_code=403,
            detail="Course tasks cannot be deleted",
        )

    db.delete(task)
    db.commit()

    # Return empty body — HTMX will swap the target element with nothing,
    # effectively removing the row.
    return HTMLResponse(content="", status_code=200)


# ─── Stats Summary (HTML fragment) ─────────────────────────────────────────────

@app.get("/stats", response_class=HTMLResponse)
def get_stats(request: Request, db: Session = Depends(get_db)):
    """
    Return a summary stats card as an HTML fragment.
    Includes: total tasks, completed, in-progress, pending, next deadline.
    """
    total = db.query(func.count(Task.id)).scalar()
    completed = db.query(func.count(Task.id)).filter(Task.status == "completed").scalar()
    in_progress = db.query(func.count(Task.id)).filter(Task.status == "in_progress").scalar()
    pending = db.query(func.count(Task.id)).filter(Task.status == "pending").scalar()

    # Next upcoming deadline (earliest due_date among non-completed tasks)
    next_task = (
        db.query(Task)
        .filter(Task.status != "completed")
        .filter(Task.due_date >= date.today())
        .order_by(Task.due_date)
        .first()
    )

    return templates.TemplateResponse(
        request=request,
        name="partials/stats_card.html",
        context={
            "total": total,
            "completed": completed,
            "in_progress": in_progress,
            "pending": pending,
            "next_task": next_task,
        },
    )


# ─── Week Navigation (HTML fragment) ──────────────────────────────────────────

@app.get("/weeks", response_class=HTMLResponse)
def get_weeks(request: Request, active_week: int = 0):
    """Return week selector buttons as an HTML fragment."""
    return templates.TemplateResponse(
        request=request,
        name="partials/week_nav.html",
        context={"weeks": range(1, 17), "active_week": active_week},
    )