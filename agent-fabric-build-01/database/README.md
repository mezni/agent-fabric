# Database

Database migrations and seed data will be introduced in BUILD-04.

Rules:
- Use Alembic for schema changes.
- Never edit an already-applied migration.
- Keep seed data deterministic and safe for local environments.
- Do not place production data or credentials in this directory.
