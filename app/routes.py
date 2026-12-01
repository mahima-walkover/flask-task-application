
from flask import Blueprint, jsonify, request, current_app

from flask_login import (
    login_user,
    logout_user,
    login_required,
    current_user
)

from app.services import (
    create_user,
    find_user_by_email,
    verify_user_password,
    create_task,
    get_user_tasks,
    get_task_by_id,
    update_task,
    delete_task
)

from app.errors import (
    bad_request_error,
    unauthorized_error,
    not_found_error,
    conflict_error,
    server_error
)


main = Blueprint("main", __name__)


# REGISTER
@main.route("/register", methods=["POST"])
def register():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return bad_request_error()

    name = data.get("name")
    email = data.get("email")
    password = data.get("password")

    if not name or not email or not password:
        return bad_request_error("All fields are required")

    if not isinstance(password, str) or len(password) < 8:
        return bad_request_error("Password must be at least 8 characters")

    user, error = create_user(name, email, password)

    if error:
        if error == "Email already registered":
            current_app.logger.warning("Registration rejected: email already registered")
            return conflict_error()
        return server_error(error)

    current_app.logger.info("User registered: user_id=%s", user.id)
    return jsonify({"message": "User registered successfully"}), 201


# LOGIN
@main.route("/login", methods=["POST"])
def login():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return bad_request_error()

    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return bad_request_error("Email and password required")

    user = find_user_by_email(email)

    if not verify_user_password(user, password):
        current_app.logger.warning("Login rejected: invalid credentials")
        return unauthorized_error("Invalid email or password")

    login_user(user)
    current_app.logger.info("User logged in: user_id=%s", user.id)

    return jsonify({
        "message": "Login successful",
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email
        }
    }), 200


# LOGOUT
@main.route("/logout", methods=["POST"])
@login_required
def logout():

    user_id = current_user.id
    logout_user()
    current_app.logger.info("User logged out: user_id=%s", user_id)

    return jsonify({"message": "Logout successful"}), 200


# CREATE TASK
@main.route("/tasks", methods=["POST"])
@login_required
def create_task_route():

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data.get("title"):
        return bad_request_error("Task title is required")

    task, error = create_task(
        title=data["title"],
        status=data.get("status", "pending"),
        user_id=current_user.id
    )

    if error:
        return server_error(error)

    current_app.logger.info(
        "Task created: task_id=%s user_id=%s",
        task.id,
        current_user.id
    )
    return jsonify({
        "message": "Task created successfully",
        "task": task.to_dict()
    }), 201


# GET ALL TASKS
@main.route("/tasks", methods=["GET"])
@login_required
def get_tasks():

    tasks = get_user_tasks(current_user.id)
    current_app.logger.info(
        "Tasks listed: count=%s user_id=%s",
        len(tasks),
        current_user.id
    )

    return jsonify({
        "tasks": [task.to_dict() for task in tasks]
    }), 200


# GET SINGLE TASK
@main.route("/tasks/<int:task_id>", methods=["GET"])
@login_required
def get_task(task_id):

    task = get_task_by_id(task_id, current_user.id)

    if task is None:
        current_app.logger.info(
            "Task not found or not owned: task_id=%s user_id=%s",
            task_id,
            current_user.id
        )
        return not_found_error()

    current_app.logger.info("Task retrieved: task_id=%s user_id=%s", task_id, current_user.id)
    return jsonify(task.to_dict()), 200


# UPDATE TASK
@main.route("/tasks/<int:task_id>", methods=["PUT"])
@login_required
def update_task_route(task_id):

    task = get_task_by_id(task_id, current_user.id)

    if task is None:
        current_app.logger.info(
            "Task update target not found or not owned: task_id=%s user_id=%s",
            task_id,
            current_user.id
        )
        return not_found_error()

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return bad_request_error()

    if "title" in data:
        if not isinstance(data["title"], str) or not data["title"].strip():
            return bad_request_error("Title cannot be empty")

    updated_task, error = update_task(
        task,
        title=data.get("title"),
        status=data.get("status")
    )

    if error:
        return server_error(error)

    current_app.logger.info(
        "Task updated: task_id=%s user_id=%s",
        updated_task.id,
        current_user.id
    )
    return jsonify({
        "message": "Task updated successfully",
        "task": updated_task.to_dict()
    }), 200


# DELETE TASK
@main.route("/tasks/<int:task_id>", methods=["DELETE"])
@login_required
def delete_task_route(task_id):

    task = get_task_by_id(task_id, current_user.id)

    if task is None:
        current_app.logger.info(
            "Task deletion target not found or not owned: task_id=%s user_id=%s",
            task_id,
            current_user.id
        )
        return not_found_error()

    success, error = delete_task(task)

    if not success:
        return server_error(error)

    current_app.logger.info("Task deleted: task_id=%s user_id=%s", task_id, current_user.id)
    return jsonify({"message": "Task deleted successfully"}), 200
