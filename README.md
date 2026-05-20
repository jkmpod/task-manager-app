# Course Task Manager — HTMX Assessment

A pre-built FastAPI backend for a 16-week course task manager. Your job: **build the frontend using HTMX**.

## Quick Start

```bash
# 1. Clone and enter the repo
git clone <repo-url>
cd task-manager-htmx

# 2. Create a virtual environment
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Seed the database (creates tasks.db with all course tasks)
python seed.py

# 5. Run the app
uvicorn main:app --reload --port 8000

# 6. Open http://localhost:8000 in your browser
```

You should see a page with a header and an empty main area. That's your starting point.

---

## The Domain

This task manager serves students enrolled in a **4-month (16-week) course**:

| Content Type | Schedule | Count |
|---|---|---|
| **Modules** | Released weekly, Weeks 1–12 | 12 |
| **Graded Assignments** | One per module, due the following week | 12 |
| **Quizzes** | Sunday after Weeks 4, 8, 12 | 3 |
| **End Term** | Week 16 | 1 |
| **Activities** | Spread across the course (reading, peer review, practice sets) | ~8 |

All of these are already in the database as default tasks. Students can also add **personal tasks** (study plans, revision goals).

---

## What's Already Built

### Backend Endpoints (all return HTML fragments, not JSON)

| Method | Path | What it returns |
|---|---|---|
| `GET` | `/tasks` | Filtered task rows. Query params: `search`, `category`, `status`, `week` |
| `GET` | `/tasks/{id}` | A single task row |
| `POST` | `/tasks` | Creates a personal task, returns the new row |
| `PUT` | `/tasks/{id}/status` | Updates status, returns the updated row |
| `DELETE` | `/tasks/{id}` | Deletes a personal task (course tasks are protected) |
| `GET` | `/stats` | Summary fragment: counts by status, next deadline |
| `GET` | `/weeks` | Week navigation fragment (list of week buttons) |

### Templates Provided

```
templates/
├── index.html              ← The shell page (your main workspace)
├── partials/
│   ├── task_row.html        ← Renders ONE task row (example partial — study this!)
│   ├── task_list.html       ← Renders the full task table body
│   ├── stats_card.html      ← Renders the stats summary panel
│   ├── task_form.html       ← Empty personal task creation form
│   └── week_nav.html        ← Week selector buttons
```

### Key File: `templates/partials/task_row.html`

This is your **reference partial**. It already has one working `hx-put` wired up as an example of inline status updating. Read it carefully — it shows the pattern you'll extend everywhere.

---

## Your Challenge (3 Hours)

### Milestone 1 — Dashboard with Search & Filters (60 min)

1. In `index.html`, make the task list load on page open using `hx-get="/tasks"` with `hx-trigger="load"`.
2. Wire up the search bar so typing filters tasks by title — use `hx-trigger="keyup changed delay:500ms"`.
3. Make the category tabs (All / Assignments / Quizzes / Activities / Personal) re-fetch the list with the right `category` param.
4. Make the week selector fetch tasks for a specific week.

### Milestone 2 — Status Updates & Task Creation (60 min)

1. The status toggle in `task_row.html` already has a demo `hx-put`. Make it fully functional: clicking a new status should update that row only (`hx-swap="outerHTML"`).
2. Build the "Add Personal Task" form. On submit, `hx-post="/tasks"` and append the new row. Clear the form after.
3. Add a delete button on personal tasks only. Use `hx-delete="/tasks/{id}"` to remove the row.

### Milestone 3 — Live Stats & Polish (60 min)

1. Make the stats panel at the top poll every 10 seconds: `hx-get="/stats"` with `hx-trigger="every 10s"`.
2. Add `hx-indicator` loading spinners on the search bar and filter buttons.
3. Add `hx-confirm="Are you sure?"` on delete buttons.
4. *(Stretch)* Use `hx-push-url` on filters so the URL reflects the current view.

---

## Rules

- **No JavaScript fetch/XHR calls.** Everything goes through HTMX attributes.
- **No full-page reloads.** If you find yourself writing `window.location.reload()`, stop.
- **Use the partials.** If you need a new response shape, create a new file in `templates/partials/`.
- **Don't modify the backend** unless you need a new query parameter or minor tweak — the endpoints are complete.

---

## How to Verify Your Work

After each milestone, check:

- [ ] Does the page load without a full refresh showing tasks?
- [ ] Does search filter as you type, with a visible delay?
- [ ] Do category filters swap the task list content?
- [ ] Does changing a task's status update only that row?
- [ ] Can you add a personal task and see it appear?
- [ ] Can you delete only personal tasks?
- [ ] Does the stats panel update automatically?
- [ ] Are there loading indicators during requests?

Good luck.
