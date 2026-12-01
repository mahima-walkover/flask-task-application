from app import db
from app.models import User, Task
from flask import current_app
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.exc import SQLAlchemyError


# ─── User Services ──────────────────────────────────────────────

def create_user(name, email, password):
    """Create a new user and save to the database.

    Returns:
        tuple: (user, error_message)
            - On success: (User object, None)
            - On failure: (None, error_message string)
    """
    # Check if email already exists
    if User.query.filter_by(email=email).first():
        return None, "Email already registered"

    user = User(
        name=name,
        email=email,
        password=generate_password_hash(password)
    )

    try:
        db.session.add(user)
        db.session.commit()
    except SQLAlchemyError:
        current_app.logger.exception("Database error while registering user")
        db.session.rollback()
        return None, "Unable to register user"

    return user, None


def find_user_by_email(email):
    """Find a user by their email address.

    Returns:
        User object or None if not found
    """
    return User.query.filter_by(email=email).first()


def verify_user_password(user, password):
    """Verify a user's password against the stored hash.

    Args:
        user: User object
        password: Plain text password to check

    Returns:
        bool: True if password matches, False otherwise
    """
    if user is None:
        return False
    return check_password_hash(user.password, password)


# ─── Task Services ──────────────────────────────────────────────

def create_task(title, status, user_id):
    """Create a new task for a user.

    Returns:
        tuple: (task, error_message)
            - On success: (Task object, None)
            - On failure: (None, error_message string)
    """
    task = Task(
        title=title,
        status=status,
        user_id=user_id
    )

    try:
        db.session.add(task)
        db.session.commit()
    except SQLAlchemyError:
        current_app.logger.exception("Database error while creating task for user_id=%s", user_id)
        db.session.rollback()
        return None, "Unable to create task"

    return task, None


def get_user_tasks(user_id):
    """Get all tasks belonging to a specific user.

    Returns:
        list: List of Task objects
    """
    return Task.query.filter_by(user_id=user_id).all()


def get_task_by_id(task_id, user_id):
    """Get a single task by ID, ensuring it belongs to the specified user.

    This prevents users from accessing other users' tasks.

    Returns:
        Task object or None if not found or not owned by the user
    """
    return Task.query.filter_by(id=task_id, user_id=user_id).first()


def update_task(task, title=None, status=None):
    """Update a task's title and/or status.

    Args:
        task: Task object to update
        title: New title (optional)
        status: New status (optional)

    Returns:
        tuple: (task, error_message)
            - On success: (updated Task object, None)
            - On failure: (None, error_message string)
    """
    if title is not None:
        task.title = title
    if status is not None:
        task.status = status

    try:
        db.session.commit()
    except SQLAlchemyError:
        current_app.logger.exception(
            "Database error while updating task_id=%s for user_id=%s",
            task.id,
            task.user_id
        )
        db.session.rollback()
        return None, "Unable to update task"

    return task, None


def delete_task(task):
    """Delete a task from the database.

    Returns:
        tuple: (success, error_message)
            - On success: (True, None)
            - On failure: (False, error_message string)
    """
    try:
        db.session.delete(task)
        db.session.commit()
    except SQLAlchemyError:
        current_app.logger.exception(
            "Database error while deleting task_id=%s for user_id=%s",
            task.id,
            task.user_id
        )
        db.session.rollback()
        return False, "Unable to delete task"

    return True, None
