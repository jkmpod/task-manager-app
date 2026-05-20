"""
Seed the database with a full 16-week course schedule.

Course: Statistics for Data Science II
Start date: Monday, January 13, 2025
"""

from datetime import date, timedelta
from models import init_db, SessionLocal, Task

# --- Course Configuration ---

COURSE_START = date(2025, 1, 13)  # Monday of Week 1

MODULES = [
    "Continuous Random Variables",
    "Probability Density Functions",
    "Cumulative Distribution Functions",
    "Expectation and Variance",
    "Common Continuous Distributions",
    "Normal Distribution and CLT",
    "Joint Continuous Distributions",
    "Conditional Distributions",
    "Moment Generating Functions",
    "Order Statistics",
    "Convergence Concepts",
    "Introduction to Estimation",
]


def week_start(week_num: int) -> date:
    """Return the Monday of a given week number (1-indexed)."""
    return COURSE_START + timedelta(weeks=week_num - 1)


def week_sunday(week_num: int) -> date:
    """Return the Sunday of a given week number."""
    return week_start(week_num) + timedelta(days=6)


def seed():
    init_db()
    db = SessionLocal()

    # Clear existing data
    db.query(Task).delete()
    db.commit()

    tasks = []

    # --- 12 Module Assignments (one per module, due the following week) ---
    for i, module_name in enumerate(MODULES, start=1):
        tasks.append(Task(
            title=f"GA{i}: {module_name}",
            description=f"Graded assignment for Module {i} — {module_name}. "
                        f"Submit solutions on the portal before the deadline.",
            category="assignment",
            module_number=i,
            week_number=i + 1 if i < 12 else 13,  # due the week after module release
            due_date=week_sunday(i + 1 if i < 12 else 13),
            status="pending",
            priority="high",
        ))

    # --- 3 Quizzes (after every 4th module: Weeks 4, 8, 12) ---
    quiz_weeks = [4, 8, 12]
    for q_num, qw in enumerate(quiz_weeks, start=1):
        modules_covered = f"Modules {(q_num - 1) * 4 + 1}–{q_num * 4}"
        tasks.append(Task(
            title=f"Quiz {q_num}: {modules_covered}",
            description=f"Timed quiz covering {modules_covered}. "
                        f"Available on Sunday of Week {qw}, 9 AM – 9 PM.",
            category="quiz",
            module_number=None,
            week_number=qw,
            due_date=week_sunday(qw),
            status="pending",
            priority="high",
        ))

    # --- End Term (Week 16) ---
    tasks.append(Task(
        title="End Term",
        description="Comprehensive final examination covering all 12 modules. "
                    "Proctored, 3-hour duration.",
        category="end_term",
        module_number=None,
        week_number=16,
        due_date=week_sunday(16),
        status="pending",
        priority="high",
    ))

    # --- Additional Activities (spread across the course) ---
    activities = [
        (1, "Set Up Study Environment",
         "Install Python, Jupyter, and required libraries. Complete the orientation checklist.",
         "low"),
        (2, "Reading: Probability Review",
         "Read Chapter 4 of the reference textbook. Focus on continuous sample spaces.",
         "medium"),
        (4, "Practice Problem Set 1",
         "Solve the 15 practice problems on PDFs and CDFs shared on the portal. Ungraded.",
         "medium"),
        (5, "Peer Review: Assignment 4",
         "Review and provide feedback on two peers' solutions to GA4 using the rubric provided.",
         "medium"),
        (7, "Mid-Course Reflection",
         "Write a 300-word reflection on your learning so far. Submit via the discussion forum.",
         "low"),
        (9, "Practice Problem Set 2",
         "Solve the 20 practice problems on joint distributions and MGFs. Ungraded.",
         "medium"),
        (11, "Reading: Estimation in Practice",
         "Read the supplementary paper on real-world estimation methods shared on the portal.",
         "low"),
        (14, "End Term Preparation Workshop",
         "Attend the live revision session (or watch the recording). Covers key problem types.",
         "high"),
    ]

    for week, title, desc, priority in activities:
        tasks.append(Task(
            title=title,
            description=desc,
            category="activity",
            module_number=None,
            week_number=week,
            due_date=week_sunday(week),
            status="pending",
            priority=priority,
        ))

    # --- Sample Personal Tasks (so the dashboard isn't empty of personal items) ---
    personal_tasks = [
        (1, "Review prerequisite: Bayes' Theorem",
         "Go through Khan Academy videos on Bayes' Theorem before Module 1.",
         "pending", "medium"),
        (3, "Form study group",
         "Find 3-4 classmates for weekly problem-solving sessions.",
         "completed", "low"),
        (6, "Revise Modules 1–4 before Quiz 2",
         "Spend 2 hours consolidating notes from the first four modules.",
         "in_progress", "high"),
        (10, "Collect formula sheet",
         "Start compiling a formula reference sheet for the End Term.",
         "pending", "medium"),
    ]

    for week, title, desc, status, priority in personal_tasks:
        tasks.append(Task(
            title=title,
            description=desc,
            category="personal",
            module_number=None,
            week_number=week,
            due_date=week_sunday(week),
            status=status,
            priority=priority,
        ))

    db.add_all(tasks)
    db.commit()
    db.close()

    total = len(tasks)
    print(f"Seeded {total} tasks:")
    print(f"  - 12 graded assignments")
    print(f"  - 3 quizzes")
    print(f"  - 1 end term")
    print(f"  - {len(activities)} activities")
    print(f"  - {len(personal_tasks)} sample personal tasks")
    print(f"\nCourse runs {COURSE_START} to {week_sunday(16)}")
    print(f"Database: tasks.db")


if __name__ == "__main__":
    seed()
