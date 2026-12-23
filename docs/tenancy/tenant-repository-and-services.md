# Tenant Repository and Services Documentation

## Repository Contract

The `PostgresTenantRepository` implements the tenant persistence contract using PostgreSQL. It maps between domain `Tenant` entities and ORM `TenantModel` records.

### Repository Methods

| Method | Description |
|--------|-------------|
| `get_by_id(tenant_id)` | Retrieve a tenant by UUID |
| `get_by_slug(slug)` | Retrieve a tenant by normalized slug |
| `add(tenant)` | Persist a new tenant (checks for duplicate slug) |
| `update(tenant)` | Update an existing tenant (raises `TenantNotFoundError` if not exists) |
| `list(offset, limit)` | Paginated list of tenants, ordered by creation date |

### Mapping Rules

#### ORM to Domain Entity (`_to_domain`)

| ORM Field | Domain Field | Transformation |
|-----------|-------------|----------------|
| `id` | `id` | UUID (preserved as-is) |
| `name` | `name` | String (preserved as-is) |
| `slug` | `slug` | String (preserved as-is, expected to be lowercase) |
| `status` | `status` | `TenantStatus(orm_status)` - maps string to enum |
| `created_at` | `created_at` | Datetime (preserved as-is) |
| `updated_at` | `updated_at` | Datetime (preserved as-is) |

#### Domain Entity to ORM (`_to_orm`)

| Domain Field | ORM Field | Transformation |
|--------------|-----------|----------------|
| `id` | `id` | UUID (preserved as-is) |
| `name` | `name` | String (preserved as-is) |
| `slug` | `slug` | String (expected to be lowercase, stored as-is) |
| `status` | `status` | String (`TenantStatus.value`) |
| `created_at` | `created_at` | Datetime (preserved as-is) |
| `updated_at` | `updated_at` | Datetime (preserved as-is) |

### Transaction Ownership

- The repository **does not** call `commit()` or `rollback()`.
- Transaction boundaries are owned by the `UnitOfWork`.
- The repository simply adds/modifies ORM entities within the active Unit of Work session.

## PostgreSQL Adapter

The `PostgresTenantRepository` uses the existing `TenantModel` ORM model:

```python
class TenantModel(Base):
    __tablename__ = "tenants"
    id = Column(UUID, primary_key=True)
    name = Column(String(150), nullable=False)
    slug = Column(String(63), nullable=False, unique=True)
    status = Column(String(20), nullable=False, default="active")
    created_at = Column(DateTime(timezone=True), nullable=False)
    updated_at = Column(DateTime(timezone=True), nullable=False)
```

### Slug Uniqueness and Concurrency Handling

- The `slug` column has a **unique constraint** at the database level.
- The repository checks for duplicate slugs **before** inserting, but the database constraint is the authoritative source.
- If a concurrent request inserts a tenant with the same slug, the `add()` method will raise an `IntegrityError` from PostgreSQL.
- In a future API integration layer, the specific `unique-constraint violation` can be mapped to `TenantAlreadyExistsError` without converting unrelated integrity errors.

## Tenant Application Service

The `TenantService` application service orchestrates tenant management operations using the Repository and Unit of Work patterns.

### Creation Flow

1. **Normalize slug**: `slug.strip().lower()`
2. **Check existence**: `repository.get_by_slug(normalized_slug)`
3. **Raise `TenantAlreadyExistsError`** if slug already exists
4. **Construct domain Tenant**: `Tenant(name=name, slug=normalized_slug)`
5. **Persist through repository**: `repository.add(tenant)`
6. **Commit through Unit of Work**: `async with unit_of_work: await unit_of_work.commit()`

### Retrieval Flow

- `get_tenant(tenant_id)`: Returns domain tenant or raises `TenantNotFoundError`
- `get_tenant_by_slug(slug)`: Returns domain tenant or raises `TenantNotFoundError`
- `list_tenants(offset, limit)`: Paginated list with bounded pagination
  - Default: `offset=0, limit=100`
  - Maximum: `limit=500`
  - Rejects: `offset < 0` or `limit < 1 or limit > 500`

### Rename Flow

1. Retrieve the tenant by ID
2. Call its domain `rename(name)` method (validates name, updates `updated_at`)
3. Persist the updated entity via `repository.update(tenant)`
4. Commit through the Unit of Work

### Dependency Injection

The service depends on the `UnitOfWork` and a `TenantRepository` instance that share the same SQLAlchemy session:

```python
async def get_tenant_service(unit_of_work=Depends(get_unit_of_work)):
    repository = PostgresTenantRepository(unit_of_work.session)
    return TenantService(
        repository=repository,
        unit_of_work=unit_of_work,
    )
```

**Architecture Boundary Rules:**

- ✅ **Core imports no SQLAlchemy** - Core only depends on enums, entities, and exceptions
- ✅ **Application imports no adapters or FastAPI** - Application depends on ports (`Repository`, `UnitOfWork`) and domain types
- ✅ **PostgreSQL adapter implements the application port** - `PostgresTenantRepository` implements the persistence contract
- ✅ **Repository does not commit transactions** - Transaction ownership belongs to `UnitOfWork`
- ✅ **Unit of Work owns transaction boundaries** - `commit()` and `rollback()` are called only by `UnitOfWork`

### Example Usage

```python
from agent_fabric.application.tenancy.services.tenant_service import TenantService
from agent_fabric.adapters.persistence.postgres.repositories.tenant_repository import (
    PostgresTenantRepository,
)
from agent_fabric.adapters.persistence.postgres.unit_of_work import SQLAlchemyUnitOfWork

# With a database session:
repo = PostgresTenantRepository(session)
uow = SQLAlchemyUnitOfWork(session)
service = TenantService(repository=repo, unit_of_work=uow)

# Create a tenant
tenant = await service.create_tenant(name="Acme Corp", slug="acme-corp")

# Retrieve a tenant
tenant = await service.get_tenant(tenant.id)

# List tenants
tenants = await service.list_tenants(offset=0, limit=10)

# Rename a tenant
renamed = await service.rename_tenant(tenant.id, name="New Acme Corp")
```