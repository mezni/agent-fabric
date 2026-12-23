# Tenant Authorization Enforcement Documentation

## Application-Level Tenant Enforcement

### Principle
Tenant isolation must be enforced at the application and persistence boundaries, not only in FastAPI endpoints. Having a valid authenticated identity does not automatically grant access to any tenant's data.

### Enforcement Pattern
The core enforcement pattern is explicit comparison between the resource's `tenant_id` and the active `TenantContext.tenant_id`:

```python
if entity.tenant_id != context.tenant_id:
    raise TenantAccessDeniedError("Resource tenant does not match the active tenant.")
```

### Key Rules
- ✅ **Always include tenant filter in SQL queries** - Never trust the caller's tenant ID
- ✅ **Validate at the repository layer** - SQL queries must include `model.tenant_id == context.tenant_id`
- ✅ **Validate at the application service layer** - Before any operation, check tenant match
- ✅ **Raise `TenantAccessDeniedError`** on any tenant mismatch
- ✅ **Never fetch by resource ID and trust the caller** - Always include tenant filter
- ✅ **Never accept arbitrary tenant ID from request body** - Derive from context
- ✅ **Never omit tenant context from application services** - It's a required parameter
- ✅ **Never use global mutable variable for current tenant** - Pass explicitly
- ✅ **Never use ContextVar as authorization source** - Explicit context propagation only

### HTTP Error Mapping (from TenantContext dependency)

| Condition | HTTP Status |
|-----------|-------------|
| Missing bearer token | 401 |
| Invalid bearer token | 401 |
| Missing `X-Tenant-ID` header | 422 |
| Invalid tenant UUID format | 422 |
| Tenant not found | 404 |
| Inactive tenant | 403 |
| Missing/inactive membership | 403 |
| Wrong principal type (service identity) | 403 |
| Tenant ID mismatch (resource vs context) | 403 |

## Repository-Level Query Filtering

### Pattern
All tenant-scoped repository methods should follow this pattern:

```python
async def get_by_id(self, entity_id: UUID, *, context: TenantContext) -> Project | None:
    statement = select(ProjectModel).where(
        ProjectModel.id == entity_id,
        ProjectModel.tenant_id == context.tenant_id,
    )
    result = await self._session.execute(statement)
    model = result.scalar_one_or_none()
    return self._to_domain(model) if model else None
```

### Insert Pattern
```python
async def add(self, entity: Project, *, context: TenantContext) -> None:
    if entity.tenant_id != context.tenant_id:
        raise TenantAccessDeniedError(
            "Resource tenant does not match the active tenant."
        )
    self._session.add(self._to_model(entity))
```

### Update/Delete Pattern
Include the tenant ID in the database query itself:

```python
async def update(self, entity: Project, *, context: TenantContext) -> None:
    statement = (
        update(ProjectModel)
        .where(ProjectModel.id == entity.id)
        .where(ProjectModel.tenant_id == context.tenant_id)
        .values(**entity.dict(exclude={"id", "tenant_id"}))
    )
    await self._session.execute(statement)
```

### Helper Function
Use `tenant_scoped_statement()` helper for common SELECT patterns:

```python
from agent_fabric.adapters.persistence.postgres.repositories.tenant_scoped_base import (
    tenant_scoped_statement,
)

statement = tenant_scoped_statement(ProjectModel, context.tenant_id)
# Can be extended with additional WHERE clauses:
# statement = select(ProjectModel).where(
#     ProjectModel.tenant_id == context.tenant_id,
#     ProjectModel.is_active == True,
# )
```

## Tenant-Owned vs Platform-Owned Data

### Tenant-Owned Data
- **Every row must have a non-null `tenant_id`**
- **Foreign key to `tenants.id`** with `ondelete="RESTRICT"`
- **Uniqueness includes `tenant_id`** when uniqueness is tenant-specific
- **Example**: `tenants` table (each tenant is one row), `tenant_memberships` (unique per tenant+user)
- **Composite foreign keys** for parent-child relationships within tenant:
  - `(parent_id, tenant_id)` → `parent_table(id, tenant_id)`
  - Prevents child referencing parent in another tenant

### Platform-Owned Data
- **May not have `tenant_id`** (system-wide configuration, metadata, etc.)
- **No tenant filter needed** for platform-level operations
- **Administrative operations** that manage tenants globally
- **Example**: tenant creation, user management, system settings

### Distinction
- **Tenant administration** is platform-scoped and requires platform authorization
- **Tenant business data** is tenant-scoped and requires `TenantContext`
- **Membership management** requires explicit authorization by platform admin or tenant admin

## Composite Foreign-Key Strategy

### Pattern for Parent-Child Relationships

When a child record belongs to a specific tenant, use a composite foreign key:

```python
# In the child table model
parent_id: Mapped[UUID] = mapped_column(
    UUID(as_uuid=True),
    ForeignKey("parent_table.id", ondelete="RESTRICT"),
    nullable=False,
)

# Combined with tenant_id for composite constraint
__table_args__ = (
    UniqueConstraint(
        "parent_id",
        "tenant_id",
        name="uq_parent_tenant",
    ),
)
```

### Benefits
- **Prevents cross-tenant references**: A child cannot reference a parent in another tenant
- **Enforces at database level**: PostgreSQL enforces the constraint
- **Application-level safety**: Even without the constraint, the application filters by tenant_id
- **Defense in depth**: Both application and database layers protect against cross-tenant access

### Example
```python
# Parent table
class ParentModel(Base):
    __tablename__ = "parents"
    id: Mapped[UUID] = mapped_column(primary_key=True)
    tenant_id: Mapped[UUID] = mapped_column(
        ForeignKey("tenants.id", ondelete="RESTRICT"),
        nullable=False,
    )
    name: Mapped[str]


# Child table with composite FK
class ChildModel(Base):
    __tablename__ = "children"
    id: Mapped[UUID] = mapped_column(primary_key=True)
    parent_id: Mapped[UUID] = mapped_column(
        ForeignKey("parents.id", ondelete="RESTRICT"),
        nullable=False,
    )
    tenant_id: Mapped[UUID] = mapped_column(
        ForeignKey("tenants.id", ondelete="RESTRICT"),
        nullable=False,
    )
    name: Mapped[str]

    __table_args__ = (
        UniqueConstraint("parent_id", "tenant_id", name="uq_parent_tenant"),
    )
```

## Defense in Depth

### Multiple Layers of Protection

1. **Application Layer** - Explicit `TenantContext` parameter in all tenant-scoped methods
2. **Repository Layer** - SQL queries always include `tenant_id` filter
3. **Database Layer** - Composite foreign keys and `tenant_id` non-null constraints
4. **API Layer** - `X-Tenant-ID` header validation before any operation
5. **Runtime Layer** - `TenantAccessDeniedError` raised on any mismatch

### Each Layer Protects Even if Others Are Bypassed
- If application code forgets tenant filter → database query returns no results (or wrong data)
- If repository code bypasses filter → application raises `TenantAccessDeniedError`
- If API header is missing → FastAPI returns 422 before operation starts
- If all layers fail → audit logging captures the incident

## PostgreSQL RLS as Future Option

### Row-Level Security
PostgreSQL RLS can provide defense-in-depth at the database level:

```sql
-- Enable RLS on a table
ALTER TABLE children ENABLE ROW LEVEL SECURITY;

-- Create policy: users can only see their tenant's children
CREATE POLICY tenant_isolation ON children
    USING (tenant_id = current_setting('app.tenant_id'));
```

### Limitations
- RLS is **not a replacement** for application-level authorization
- RLS policies can be complex to manage correctly
- RLS adds overhead and requires careful testing
- **Recommended as supplementary**, not primary, enforcement mechanism

### When to Consider RLS
- High-security environments with many tenants
- Scenarios where bypassing application layer is a concern
- When additional database-level assurance is desired
- Not needed for internal tools with trusted clients

## Cross-Tenant Test Strategy

### Integration Tests (PostgreSQL Required)

Test scenarios that must validate PostgreSQL-specific behavior:

1. **Tenant A retrieves its own records** - Verifies positive case
2. **Tenant B cannot retrieve Tenant A's records** - Verifies cross-tenant rejection
3. **Tenant A cannot update Tenant B's records** - Verifies update enforcement
4. **Tenant A cannot delete Tenant B's records** - Verifies delete enforcement
5. **Tenant A cannot insert record assigned to Tenant B** - Verifies insert enforcement
6. **Pagination never returns records belonging to another tenant** - Verifies list pagination
7. **Filtering and sorting cannot escape tenant scope** - Verifies query constraints
8. **Cross-tenant parent-child references are rejected** - Verifies composite FK

### Unit Tests (No Database Required)

Test enforcement patterns without database:

1. **TenantContext mismatch raises `TenantAccessDeniedError`**
2. **`tenant_scoped_statement` always includes `tenant_id` filter**
3. **Repository methods require `context: TenantContext` parameter**
4. **No concrete PostgreSQL imports in Core layer**
5. **Architecture boundary checks pass**

### Test Isolation
- Each test gets its own database transaction
- Tenants are created and verified independent
- Cross-tenant operations are explicitly tested and must fail
- No test should assume shared state between tenants

## Roadmap Update

This step completes the tenant authorization enforcement layer. The roadmap should be updated only after:

1. ✅ All unit tests pass (enforcement patterns, architecture checks)
2. ✅ All integration tests pass (PostgreSQL isolation behavior)
3. ✅ Architecture validation tests pass (boundary checks)
4. ✅ Documentation is written and reviewed
5. ✅ No new infrastructure dependencies introduced in Core
6. ✅ Existing functionality not degraded (regression test suite passes)