
from flask import current_app, jsonify


# ─── Helper functions for custom errors ─────────────────────────

def error_response(message, status_code):
    """Return a JSON error response with the given message and status code."""
    return jsonify({"error": message}), status_code


def bad_request_error(message="Valid JSON required"):
    """Return a 400 Bad Request error."""
    return error_response(message, 400)


def unauthorized_error(message="Please login first"):
    """Return a 401 Unauthorized error."""
    return error_response(message, 401)


def not_found_error(message="Task not found"):
    """Return a 404 Not Found error."""
    return error_response(message, 404)


def conflict_error(message="Email already registered"):
    """Return a 409 Conflict error."""
    return error_response(message, 409)


def server_error(message="Something went wrong"):
    """Return a 500 Internal Server Error."""
    return error_response(message, 500)


# ─── Global Flask error handlers ────────────────────────────────

def register_error_handlers(app):

    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({
            "error": "Bad Request",
            "message": "Invalid request data"
        }), 400

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            "error": "Not Found",
            "message": "Requested resource not found"
        }), 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        return jsonify({
            "error": "Method Not Allowed",
            "message": "HTTP method not supported"
        }), 405

    @app.errorhandler(500)
    def internal_server_error(error):
        current_app.logger.error(
            "Unhandled server error",
            exc_info=(type(error), error, error.__traceback__)
        )
        return jsonify({
            "error": "Internal Server Error",
            "message": "Something went wrong"
        }), 500
