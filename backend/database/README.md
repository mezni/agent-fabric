# Database

PostgreSQL is the transactional persistence baseline. SQLAlchemy 2.x async sessions
are request-scoped; Alembic owns schema migrations. Do not create or mutate schema
at application startup. Tenant isolation and row-level security will be introduced
with the tenant/domain implementation and must be enforced before tenant data is stored.
