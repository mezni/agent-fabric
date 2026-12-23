# Architecture Overview

## Multi-Tenancy Model

Agent Fabric employs a **logical multi-tenancy model** where isolation is primarily achieved through application-level logic rather than database-level schemas. The system is designed to support multiple concurrent tenants, each with their own data isolation and configuration.

### Key Characteristics:

- **Tenant Identification**: Tenants are identified via JWT `aud` (audience) claims and configuration settings. The `jwt_audience` field in settings determines which tenant a request belongs to.

- **Data Isolation**: Tenant isolation is enforced at the application layer through repository queries that filter by tenant ID. The PostgreSQL schema is shared, but each tenant's data is logically isolated through `tenant_id` columns on business entities.

- **Tenant Configuration**: Tenant-specific configuration (issuer, key paths, settings) is loaded per-request or cached per-tenant. The system supports dynamic tenant onboarding without requiring application restarts.

- **Tenant Scopes**: The system supports different scope types (`PLATFORM`, `TENANT`) to distinguish between global platform operations and tenant-specific operations.

### Tenant Context Lifecycle

The tenant context is managed throughout the request lifecycle:

1. **Request Entry**: Tenant context is established from the JWT token's `aud` claim or from explicit tenant identification in the request.

2. **Context Propagation**: Tenant context propagates through the dependency injection chain:
   - `get_current_principal` → establishes authenticated principal
   - `get_local_authentication_service` → receives `UnitOfWork` with tenant-aware repositories
   - Repository queries automatically filter by tenant ID

3. **Context Cleanup**: Tenant context is scoped to the request lifecycle. The `UnitOfWork` pattern ensures proper transaction boundaries and context cleanup.

4. **Thread Safety**: Tenant context is request-local and thread-safe. The `lru_cache` on providers is keyed by tenant where appropriate, or is process-scoped with explicit cache refresh mechanisms for tenant onboarding.

### Tenant Ownership of Business Resources

Each business resource in Agent Fabric owns a tenant ID, creating explicit ownership semantics:

#### Entity Ownership:

| Entity | Tenant Field | Isolation Method |
|--------|-------------|------------------|
| `User` | `tenant_id` | Repository queries filter by tenant |
| `Credential` | `tenant_id` | Owned by user's tenant |
| `Role` | `tenant_id` (or NULL for platform roles) | Platform roles apply globally; tenant roles are tenant-scoped |
| `Permission` | Global (no tenant field) | Permissions are global; scope determines applicability |
| `Assignment` | `tenant_id` | Links principal to role within tenant context |

#### Ownership Rules:

- **Platform Roles**: `scope_type = PLATFORM`, `tenant_id = NULL`. Apply to all tenants globally.
- **Tenant Roles**: `scope_type = TENANT`, `tenant_id = <specific_tenant>`. Only apply to the owning tenant's principals.
- **User Ownership**: Each user belongs to exactly one tenant. Cross-tenant access is denied at the repository level.
- **Resource CRUD**: Create/Read/Update/Delete operations check tenant ownership before executing. The repository layer enforces `WHERE tenant_id = CurrentTenantId`.

#### Example - User Creation:

```python
# The repository automatically sets tenant_id from the context
await uow.repository(User).add(
    UserModel(
        id=user.id,
        email=user.email.value,
        tenant_id=current_tenant_id,  # Set from context, not from user input
        # ... other fields
    )
)
```

### Repository-Level Isolation

The repository pattern provides the abstraction layer for tenant isolation:

#### Repository Interface:

```python
class Repository(Protocol[EntityT, IdT]):
    async def get_by_id(self, entity_id: IdT) -> EntityT | None: ...
    async def add(self, entity: EntityT) -> None: ...
    async def delete(self, entity: EntityT) -> None: ...
    async def list(
        self,
        *,
        offset: int = 0,
        limit: int = 100,
    ) -> list[EntityT]: ...
    async def get_by_email(self, email: str) -> EntityT | None: ...
    async def get_by_credential_user_id(self, user_id: UUID) -> EntityT | None: ...
```

#### Isolation Implementation:

```python
# In the SQLAlchemy repository implementation:
async def get_by_email(self, email: str) -> ModelT | None:
    statement = select(self.model).where(
        and_(
            self.model.email == email,
            self.model.tenant_id == current_tenant_id,  # Isolation filter
        )
    )
    result = await self.session.scalars(statement)
    return result.one_or_none()
```

#### Key Isolation Points:

1. **Query Filters**: All repository queries include `tenant_id = current_tenant_id` filter
2. **Creation**: New entities receive `tenant_id` from the current context, not from user input
3. **Updates**: Update operations verify the entity belongs to the current tenant
4. **Deletion**: Delete operations check tenant ownership before removing
5. **Relationships**: Foreign key relationships include tenant_id for cross-entity isolation

#### Repository Methods with Isolation:

```python
class SQLAlchemyRepository(Generic[ModelT, IdT]):
    async def get_by_id(
        self, entity_id: IdT, *, tenant_id: UUID | None = None
    ) -> ModelT | None: ...
    async def get_by_email(
        self, email: str, *, tenant_id: UUID | None = None
    ) -> ModelT | None: ...
    async def get_by_credential_user_id(
        self, user_id: UUID, *, tenant_id: UUID | None = None
    ) -> ModelT | None: ...
    async def get_user_assignments(
        self, principal_id: UUID, *, tenant_id: UUID | None = None
    ) -> list[RoleAssignment]: ...
    async def get_service_identity_assignments(
        self, principal_id: UUID, *, tenant_id: UUID | None = None
    ) -> list[RoleAssignment]: ...
```

### Background Job Tenant Propagation

Background jobs must preserve tenant context to maintain data isolation:

#### Job Payload Structure:

```python
class BackgroundJobPayload(BaseModel):
    tenant_id: UUID  # Explicit tenant identification
    job_type: str
    payload: dict  # Job-specific data
    metadata: dict  # Additional metadata
```

#### Propagation Mechanisms:

1. **Job Scheduling**: When scheduling background jobs, the current tenant ID is included in the job payload.

2. **Job Worker Initialization**: Each background job worker reads the tenant ID from the payload and sets it as the current context before executing.

3. **Context Isolation**: Background jobs have their own tenant context. A job for Tenant A cannot access Tenant B's data even if running in the same process.

4. **Redis/Nats Queue**: Job queue messages include `tenant_id` as a required field. The worker deserializes and sets the context.

5. **Error Handling**: If a job's tenant ID doesn't match the expected context, the job is either rejected or logged for investigation.

#### Example - User Invitation Job:

```python
@celery.task(bind=True)
def send_welcome_email(self, user_id: UUID, template_id: str):
    # Set tenant context from job payload
    current_tenant_id = self.request.tenant_id
    
    # Verify user belongs to this tenant
    user = await uow.repository(User).get_by_id(user_id, tenant_id=current_tenant_id)
    if user is None:
        raise ValueError("User not found in tenant context")
    
    # Execute job with tenant context
    # ... send email logic
```

### Relationship Between IAM and Tenancy

The Identity and Access Management (IAM) system and tenancy are deeply intertwined:

#### IAM Responsibilities:

- **Authentication**: Verifying principal identities via JWT tokens
- **Authorization**: Checking permissions within the tenant context
- **User Management**: Creating, updating, and deactivating users within tenants
- **Role Assignment**: Managing role assignments scoped to tenants
- **Credential Management**: Handling password hashes and authentication data

#### Tenant Responsibilities:

- **Tenant Configuration**: Setting up issuer, key paths, and configuration per tenant
- **Tenant Onboarding**: Adding new tenants to the system
- **Tenant Offboarding**: Removing tenants and transferring/owning data
- **Tenant Quotas**: Setting limits on users, roles, resources per tenant
- **Tenant Monitoring**: Monitoring usage and health per tenant

#### Interactions:

| IAM Operation | Tenant Impact |
|--------------|--------------|
| `User creation` | User is assigned to tenant; tenant_id is set from context |
| `Role assignment` | Role must match tenant scope (PLATFORM vs TENANT) |
| `Permission check` | Permission must be valid within tenant context |
| `Token verification` | Token's `aud` claim must match tenant's `jwt_audience` |
| `Password reset` | Reset respects tenant's Argon2 parameters |
| `Account deactivation` | Deactivated user cannot log in within tenant |

#### Data Flow:

```
Client Request
    ↓ (JWT token with aud claim)
    ↓ (Tenant identification from aud)
    ↓ (IAM verifies token + tenant context)
    ↓ (Authorization check within tenant)
    ↓ (Repository queries filter by tenant_id)
    ↓ (Business logic executes with tenant isolation)
    ↓ (Response returned)
```

### Future PostgreSQL RLS Evaluation

**Current State**: Tenant isolation is achieved at the application layer through repository-level filters.

**Future Enhancement**: PostgreSQL Row Level Security (RLS) can provide database-enforced isolation.

#### RLS Benefits:

1. **Database-Enforced Isolation**: The database, not the application, enforces tenant boundaries.
2. **Reduced Application Complexity**: No need to add `tenant_id` filters to every query.
3. **Security Defense-in-Depth**: Even if application logic has a bug, the database enforces isolation.
4. **Performance**: PostgreSQL RLS can be more efficient than application-level filtering for large datasets.

#### RLS Implementation Plan:

1. **Create Tenant-Policies**: Define RLS policies per tenant on relevant tables.

   ```sql
   CREATE POLICY tenant_isolation ON users
   USING (tenant_id = current_setting('app.tenant_id'));
   ```

2. **Set `app.tenant_id`**: The application sets the tenant_id GUC (Grand Unified Configuration) at connection time.

3. **Remove Application Filters**: Gradually remove `tenant_id` filters from repository queries as RLS policies take effect.

4. **Testing**: Validate that RLS policies work correctly with the existing repository layer.

5. **Migration Path**:
   - Phase 1: Application-level isolation (current)
   - Phase 2: Add RLS policies alongside application filters
   - Phase 3: Remove application filters, rely solely on RLS
   - Phase 4: Validate performance and security

#### RLS Considerations:

| Consideration | Current | With RLS |
|--------------|---------|----------|
| Isolation Enforcement | Application layer | Database layer |
| Query Complexity | Add `tenant_id` filter to each query | No application changes needed |
| Bug Impact | Application bug can leak data | Database RLS prevents data leakage |
| Performance | Application filters each query | PostgreSQL optimizes RLS |
| Tenant Switching | Set context, run queries | Set `app.tenant_id` GUC |
| Multi-Tenant Tooling | Custom repository logic | PostgreSQL native features |
| Hard Migration | Required to switch | Gradual migration path |

#### Recommended Timeline:

| Quarter | Action |
|---------|--------|
| Q1 | Prove application-level isolation works reliably |
| Q2 | Implement RLS policies on core tables (users, roles, assignments) |
| Q3 | Set `app.tenant_id` GUC at connection time |
| Q4 | Remove application-level `tenant_id` filters, rely on RLS |
| Ongoing | Monitor performance, validate security, document migration |

### Summary Diagram

```
+---------------------+     +--------------------+     +--------------------+
|   Client Application|     |   Background Jobs  |     |   Admin Operations |
+---------------------+     +--------------------+     +--------------------+
         |                          |                          |
         |  JWT token (aud claim) |                          |
         |                          |                          |
         v                          v                          v
+---------------------+     +--------------------+     +--------------------+
|   IAM Service       |     |   Tenant Context   |     |   Tenant Config    |
| - Authn/Authz      |     | - tenant_id GUC    |     | - issuer/keys per  |
| - User Mgmt        |     | - Context lifecycle|     |   tenant           |
| - Role Mgmt        |     | - Propagation      |     | - Onboarding flow  |
+---------------------+     +--------------------+     +--------------------+
         |                          |                          |
         v                          v                          v
+---------------------+     +--------------------+     +--------------------+
|   PostgreSQL        |     |   Repository Layer |     |   Monitoring       |
| - Tables with      |     | - tenant_id filters|     | - Per-tenant       |
|   tenant_id columns|     | - Isolation logic  |     |   metrics          |
| - RLS (future)     |     +--------------------+     +--------------------+
+---------------------+
```

### Key Takeaways

1. **Application-First**: Tenant isolation starts at the application layer using repository patterns. This is proven, testable, and debuggable.

2. **RLS Path**: PostgreSQL RLS provides a future upgrade path for database-enforced isolation without requiring a complete rewrite.

3. **Context Propagation**: Tenant context must flow through the entire request/job lifecycle. Missing context = security vulnerability.

4. **IAM-Tenancy Interlock**: IAM and tenancy are co-dependent. Token verification establishes context; all subsequent operations respect that context.

5. **Safety Net**: Repository-level `tenant_id` filters provide safety even before RLS is implemented. They can be gradually replaced by RLS policies.

6. **Observability**: Per-tenant metrics and monitoring are essential for multi-tenant SaaS applications. Track usage, errors, and performance per tenant.

---
*Document generated for Agent Fabric Architecture Overview - Multi-Tenancy Module.*