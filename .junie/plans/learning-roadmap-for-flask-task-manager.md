---
sessionId: session-261113-152607-wosi
---

# Learning Roadmap

### Overview

This roadmap is designed to take you from your current solid foundation to a production-ready Flask API developer. Each step builds on the previous one, and you'll implement each improvement yourself so you internalize the concepts.

---

### Step 1: Add Logging to the 500 Error Handler

**Goal:** Learn why logging matters and how to capture uncaught errors.

**What to do:**
- Open `app/errors.py`.
- Import `current_app` from Flask.
- Add `current_app.logger.exception("Unhandled server error")` inside the `internal_server_error()` handler.

**Why this first:** It's a one-line change but teaches you the most important debugging habit — if something crashes, you need to know what happened. Right now, your 500 handler returns JSON but never logs the error, so you'd be blind to bugs.

**Concepts you'll learn:**
- Difference between what the client sees vs. what the developer sees
- How `logger.exception()` captures the full traceback
- Why the 500 handler is a "safety net"

---

### Step 2: Add Machine-Readable Error Codes to All Responses

**Goal:** Learn how clients programmatically handle errors.

**What to do:**
- Update every error response in `errors.py` and `routes.py` to include an `error_code` field.
- For example, change `{"error": "Unable to register user"}` to `{"error_code": "registration_failed", "message": "Unable to register user"}`.

**Why this second:** It builds on Step 1 and teaches you that error messages serve two audiences — humans (readable message) and machines (stable error code). Clients check codes, not strings.

**Concepts you'll learn:**
- Why human-readable strings are fragile for programmatic checks
- How error codes enable clients to handle errors with `if error_code == "..."`
- Consistency across all error responses

---

### Step 3: Distinguish Database Error Types

**Goal:** Learn that not all database errors are the same — some are the client's fault, some are retryable.

**What to do:**
- In `routes.py`, import `IntegrityError` and `OperationalError` from `sqlalchemy.exc`.
- Replace the single `except SQLAlchemyError` block in each route with multiple except blocks:
  - `IntegrityError` → return 409 (client's fault, e.g., duplicate key)
  - `OperationalError` → return 503 (server's fault, but retryable)
  - `SQLAlchemyError` → return 500 (catch-all)

**Why this third:** You already use `try-except` correctly. Now you'll learn to respond differently based on *why* the database failed, which is a key skill in real-world APIs.

**Concepts you'll learn:**
- The difference between 409 (Conflict), 503 (Service Unavailable), and 500 (Internal Error)
- How `IntegrityError` means a constraint was violated (client's problem)
- How `OperationalError` means the database is unreachable (temporary server problem)

---

### Step 4: Create Custom Exception Classes

**Goal:** Learn how to replace scattered `return jsonify(...), 400` calls with a clean, centralized exception system.

**What to do:**
- Create a new file `app/exceptions.py`.
- Define a base `AppException` class with `status_code`, `error_code`, and a `to_dict()` method.
- Create subclasses: `BadRequestException`, `NotFoundException`, `ConflictException`, `DatabaseException`.
- In `errors.py`, add a handler for `AppException` that calls `error.to_dict()`.
- Refactor one route (e.g., `register()`) to raise `BadRequestException("All fields are required")` instead of returning JSON directly.

**Why this fourth:** This is the biggest conceptual jump — moving from inline error returns to a structured exception hierarchy. Start with one route to understand the pattern before applying it everywhere.

**Concepts you'll learn:**
- Why exceptions are better than inline returns (separation of concerns)
- How inheritance works in Python (base class → subclasses)
- How Flask's `@app.errorhandler()` can catch custom exception types
- The DRY principle — define error behavior once, use everywhere

---

### Step 5: Add Schema-Based Validation

**Goal:** Learn how to replace manual `if` checks with a declarative validation library.

**What to do:**
- Install `marshmallow` (`pip install marshmallow`).
- Create `app/schemas.py` with `RegisterSchema` and `TaskSchema`.
- Refactor the `register()` route to use `RegisterSchema().load(data)` instead of manual checks.
- Handle `ValidationError` from marshmallow and return field-level errors.

**Why this fifth:** After understanding exceptions, you'll learn how validation libraries automate the input checks you've been writing manually. This reduces boilerplate and improves error messages.

**Concepts you'll learn:**
- Declarative vs. imperative validation
- How schemas define rules once and reuse them
- Field-level error messages (e.g., `{"name": ["Field required"], "email": ["Invalid email"]}`)
- Why 422 (Unprocessable Entity) is the standard status code for validation errors

---

### Step 6: Add Request ID Logging

**Goal:** Learn how to trace requests through logs in a real application.

**What to do:**
- In `routes.py` or a new `app/middleware.py`, add a `@main.app.before_request` hook that generates a UUID and stores it on `request.request_id`.
- Add a `@main.app.after_request` hook that logs the request ID with the response status code.
- Include the request ID in error responses so clients can reference it when reporting bugs.

**Why this sixth:** This teaches you observability — how developers debug issues in production by correlating logs with specific requests.

**Concepts you'll learn:**
- Flask's `before_request` and `after_request` hooks
- How UUIDs work as unique identifiers
- Why request IDs are essential for debugging in production
- Log correlation — finding all log entries for a single request

---

### Step 7: Add Pagination to the Tasks Endpoint

**Goal:** Learn how to handle large datasets efficiently.

**What to do:**
- Modify the `GET /tasks` endpoint to accept `page` and `per_page` query parameters.
- Use SQLAlchemy's `.paginate()` method instead of `.all()`.
- Return the tasks along with metadata (total pages, current page, total items).

**Why this seventh:** So far your app returns all tasks at once. Real apps need pagination when there are hundreds or thousands of records. This teaches you query parameters and database-level pagination.

**Concepts you'll learn:**
- Query parameters (`?page=2&per_page=10`)
- Database-level pagination (`.paginate()` vs. `.offset().limit()`)
- Why returning all records at once is a performance problem
- Response metadata (total, pages, next, prev)

---

### Step 8: Write Tests for Your API

**Goal:** Learn how to validate your API behavior automatically.

**What to do:**
- Install `pytest` and `pytest-flask`.
- Create a `tests/` directory with `test_auth.py` and `test_tasks.py`.
- Write tests for: registration (success, duplicate email, short password), login (success, wrong password), and task CRUD operations.
- Use Flask's test client to send requests and assert responses.

**Why this eighth:** After building all these improvements, you'll learn how to write tests that verify everything works — and continues to work after future changes.

**Concepts you'll learn:**
- Test-driven development mindset
- Flask's test client (`client.post()`, `client.get()`)
- Assertions and test fixtures
- Why tests give you confidence when refactoring

---

### How to Use This Roadmap

1. **Complete each step fully** before moving to the next.
2. **After each step, test your API** manually (using curl, Postman, or your browser) to see the change in action.
3. **Try to break things** — send bad requests, disconnect the database, etc. — to see how your error handling responds.
4. **Don't copy-paste.** Type each change yourself so you internalize the pattern.
5. **Ask questions** if a concept doesn't make sense — I'll explain it with diagrams and examples.

You're already doing 80% of what matters (app factory, blueprint, try-except, rollback, logging). These steps will take you to 100%.

# Delivery Steps

### ✓ Step 1: Step 1 - Add logging to the 500 error handler
Teach you why and how to log uncaught errors so you can debug crashes in production.
- Add `current_app.logger.exception()` to the 500 handler in `app/errors.py`.
- Explain the difference between client-facing messages and developer-facing logs.
- Show you how to trigger a 500 error and verify it gets logged.

### ✓ Step 2: Step 2 - Add machine-readable error codes to all responses
Teach you how to structure error responses for both humans and machines.
- Add an `error_code` field to every error response in `errors.py` and `routes.py`.
- Explain why clients check codes instead of parsing human-readable strings.
- Demonstrate how a client would handle different error codes programmatically.

### ✓ Step 3: Step 3 - Distinguish database error types
Teach you that database failures have different causes and require different responses.
- Import `IntegrityError` and `OperationalError` in `routes.py`.
- Replace single `except SQLAlchemyError` blocks with multiple handlers.
- Map each error type to the correct HTTP status code (409, 503, 500).
- Explain when each error occurs in real-world scenarios.

### ✓ Step 4: Step 4 - Create custom exception classes
Teach you how to centralize error handling with a structured exception hierarchy.
- Create `app/exceptions.py` with a base `AppException` and subclasses.
- Add a centralized handler in `errors.py` for all custom exceptions.
- Refactor one route to raise exceptions instead of returning JSON inline.
- Explain the DRY principle and separation of concerns.

### ✓ Step 5: Step 5 - Add schema-based validation with Marshmallow
Teach you how to replace manual validation with a declarative library.
- Install and configure `marshmallow`.
- Create `app/schemas.py` with validation schemas.
- Refactor the `register()` route to use schema validation.
- Explain field-level error messages and the 422 status code.

### ✓ Step 6: Step 6 - Add request ID logging for traceability
Teach you how to trace requests through logs in production.
- Add `before_request` and `after_request` hooks to generate and log request IDs.
- Include request IDs in error responses.
- Explain log correlation and why it matters for debugging.

### ✓ Step 7: Step 7 - Add pagination to the tasks endpoint
Teach you how to handle large datasets efficiently.
- Modify `GET /tasks` to accept `page` and `per_page` query parameters.
- Use SQLAlchemy's `.paginate()` method.
- Return pagination metadata (total, pages, current page).
- Explain why returning all records at once is a performance problem.

### ✓ Step 8: Step 8 - Write tests for the API
Teach you how to validate your API behavior automatically with tests.
- Set up `pytest` and Flask's test client.
- Write tests for auth routes (register, login, logout).
- Write tests for task CRUD operations.
- Explain test fixtures, assertions, and the value of automated testing.