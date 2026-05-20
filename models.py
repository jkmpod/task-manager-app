from sqlalchemy import create_engine, Column, Integer, String, Date, Enum
from sqlalchemy.orm import declarative_base, sessionmaker
import enum

DATABASE_URL = "sqlite:///./tasks.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class TaskCategory(str, enum.Enum):
    assignment = "assignment"
    quiz = "quiz"
    end_term = "end_term"
    activity = "activity"
    personal = "personal"


class TaskStatus(str, enum.Enum):
    pending = "pending"
    in_progress = "in_progress"
    completed = "completed"


class TaskPriority(str, enum.Enum):
    low = "low"
    medium = "medium"
    high = "high"


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    title = Column(String, nullable=False)
    description = Column(String, default="")
    category = Column(String, nullable=False)  # assignment, quiz, end_term, activity, personal
    module_number = Column(Integer, nullable=True)  # null for activities not tied to a module
    week_number = Column(Integer, nullable=False)  # which week this task belongs to (1-16)
    due_date = Column(Date, nullable=False)
    status = Column(String, default="pending")  # pending, in_progress, completed
    priority = Column(String, default="medium")  # low, medium, high

    @property
    def is_deletable(self):
        return self.category == "personal"

    @property
    def status_color(self):
        colors = {
            "pending": "yellow",
            "in_progress": "blue",
            "completed": "green",
        }
        return colors.get(self.status, "gray")

    @property
    def category_label(self):
        labels = {
            "assignment": "Assignment",
            "quiz": "Quiz",
            "end_term": "End Term",
            "activity": "Activity",
            "personal": "Personal",
        }
        return labels.get(self.category, self.category)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    Base.metadata.create_all(bind=engine)
