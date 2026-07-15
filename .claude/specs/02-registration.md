# Spec: Registration

## Overview
This step implements user registration for Spendly. Currently `GET /register` only
renders a static form with no submission handling. This step adds the `POST /register`
handler that validates input, hashes the password, inserts a new user into the `users`
table, on sucess user is shown with a sucess messageand then  redirects to page.
this is the entry point for all authenticated features that follow.

## Depends on
- Step 1 (Database Setup) — requires `get_db()`, `init_db()`, and the `users` table
  with `name`, `email`, `password_hash` columns to already exist.

## Routes
- `POST /register` — accept form submission, validate fields, hash password, insert
  user, then redirect to `login` (or start a session and redirect to a logged-in page
  if sessions exist) — public
- `GET /register` — already implemented, renders the form — public (unchanged)

## Database changes
No database changes. The `users` table already has the required columns
(`name`, `email`, `password_hash`, `created_at`) per `database/db.py`.

New DB function needed in `database/db.py`:
- `create_user(name, email, password_hash)` — parameterized `INSERT` into `users`,
  returns the new user id. Must let the caller catch `sqlite3.IntegrityError` for
  duplicate email (UNIQUE constraint) rather than swallowing it.

## Templates
- **Create:** none
- **Modify:** `templates/register.html` — change `<form method="POST" action="/register">`
  to `<form method="POST" action="{{ url_for('register') }}">` (never hardcode URLs);
  keep the existing `{% if error %}` block for validation/duplicate-email errors

## Files to change
- `app.py` — add `POST` method to the `/register` route, implement validation and
  the create-user flow
- `database/db.py` — add `create_user(name, email, password_hash)`
- `templates/register.html` — fix hardcoded form action to use `url_for()`

## Files to create
None.

## New dependencies
No new dependencies. `werkzeug.security.generate_password_hash` is already used in
`database/db.py`.

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterized queries only — never f-strings in SQL
- Passwords hashed with `werkzeug.security.generate_password_hash` before storage
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- DB logic stays in `database/db.py`, never inline in `app.py`
- Never hardcode URLs in templates — always use `url_for()`
- Duplicate email must render `register.html` again with a friendly `error` message,
  not a raw traceback or bare error string
- Do not implement `/logout`, `/profile`, or any other stub route as part of this step

## Definition of done
- [ ] Submitting the register form with valid, unique name/email/password creates a
      row in `users` with a hashed (not plaintext) password
- [ ] Submitting with an email that already exists re-renders `register.html` with a
      visible error message and does not create a duplicate row
- [ ] Submitting with a missing required field re-renders the form with an error
      instead of raising a 500
- [ ] `templates/register.html` form action uses `url_for('register')`, not a
      hardcoded string
- [ ] App still starts cleanly on port 5001 with no errors
- [ ] All new queries in `database/db.py` use `?` parameterized placeholders
