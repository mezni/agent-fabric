
.PHONY: db-revision db-upgrade db-downgrade db-current db-history

# Create a migration
# Usage: make db-revision MSG="create users table"
db-revision:
	uv run alembic revision --autogenerate -m "$(MSG)"

# Apply all pending migrations
db-upgrade:
	uv run alembic upgrade head

# Roll back one migration
db-downgrade:
	uv run alembic downgrade -1

# Display current database revision
db-current:
	uv run alembic current

# Display migration history
db-history:
	uv run alembic history

