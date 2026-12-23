# Agent Configuration Validation

## Schema version

The initial supported schema version is `agent-fabric/v1`.

## Configuration sections

| Section | Purpose |
|---|---|
| `api_version` | Configuration contract version. Must be `agent-fabric/v1`. |
| `agent.name` | Display name of the agent. Human-readable, max 150 characters. |
| `agent.slug` | Stable agent identifier within a tenant. Lowercase, hyphen-separated, max 63 characters. Must match pattern `^[a-z0-9](?:[a-z0-9-]*[a-z0-9])?$`. |
| `agent.description` | Agent description. Max 2,000 characters. May be empty. |
| `agent.model` | Symbolic provider and model reference. Contains `provider` (e.g., `openai`, `anthropic`) and `model` (e.g., `gpt-4`, `claude-3`). |
| `agent.instructions` | System instructions for the agent. Contains `system` field with the primary directive. |
| `agent.capabilities.tools` | Required tool capabilities. Declares tool needs (not permissions). Each entry is a namespaced capability string (e.g., `github.pull_request.read`). |
| `agent.execution` | Execution limits. Contains `max_iterations` (1-50) and `timeout_seconds` (1-3600). |
| `agent.security.approval_required` | Capabilities requiring explicit approval. Must be a subset of `agent.capabilities.tools`. |

## Security rules

1. **approval_required must be declared in capabilities.tools**
   - Any capability listed in `agent.security.approval_required` must also appear in `agent.capabilities.tools`
   - This is a cross-field validation enforced by the Pydantic `model_validator`
   - If undeclared approval requirements exist, a `ValueError` is raised listing the missing capabilities

2. **capabilities.tools declares requirements, not permissions**
   - Listing a tool in `capabilities.tools` does NOT grant execution permission
   - Actual authorization is decided by the Tool Execution Gateway independently
   - The registry only declares what the agent **needs**, not what it can access

3. **Credentials are never embedded**
   - Provider/model references are symbolic; actual credentials are resolved
     through the secret-management abstraction at runtime
   - Agent definitions must not contain API keys, tokens, or secret values

4. **Tenant identity is from execution context**
   - The agent definition does not contain `tenant_id`
   - Tenant identity is supplied by the trusted execution context (JWT, middleware)
   - This enables runtime-independent agent specifications

5. **Provider/model references must be validated against configured gateways**
   - The `model.provider` and `model.model` fields reference configured LLM gateways
   - Validation against gateway configurations is performed at deployment/publishing time
   - Invalid references are caught during the publishing workflow

## Configuration contract example

```yaml
api_version: agent-fabric/v1
agent:
  name: code-reviewer
  slug: code-reviewer
  description: Reviews source code and identifies defects.
  model:
    provider: openai
    model: gpt-4
    temperature: 0.1
  instructions:
    system: |
      Review the provided source code.
      Identify correctness, security, and maintainability issues.
  capabilities:
    tools:
      - github.pull_request.read
      - github.pull_request.write
  execution:
    max_iterations: 10
    timeout_seconds: 300
  security:
    approval_required:
      - github.pull_request.write
```

## Validation rules summary

- **`api_version`**: Must be exactly `agent-fabric/v1` (Literal constraint)
- **`agent.name`**: Required, min 1, max 150 characters, whitespace-stripped
- **`agent.slug`**: Required, matches `^[a-z0-9](?:[a-z0-9-]*[a-z0-9])?$`, max 63 characters, lowercase
- **`agent.description`**: Optional, max 2,000 characters, whitespace-stripped, empty string allowed
- **`agent.model.provider`**: Required, min 2, max 80 characters, lowercase pattern `^[a-z][a-z0-9_-]*$`
- **`agent.model.model`**: Required, min 1, max 150 characters
- **`agent.model.temperature`**: Optional, float, 0.0-2.0, default 0.1
- **`agent.model.max_tokens`**: Optional, int, 1-200000, default None
- **`agent.instructions.system`**: Required, min 1, max 20,000 characters
- **`agent.capabilities.tools`**: Tuple of capability strings, max 100 items each matching `^[a-z][a-z0-9_-]*(?:\.[a-z][a-z0-9_-]*)+$`
- **`agent.execution.max_iterations`**: int, 1-50, default 10
- **`agent.execution.timeout_seconds`**: int, 1-3600, default 300
- **`agent.security.approval_required`**: Tuple of capability strings, max 100 items, must be subset of `capabilities.tools`

## Error handling

Validation errors are collected as field-level strings in the format `field.path: reason` and raised as `AgentConfigValidationError`. This allows callers to present specific feedback to editors or operators.

Invalid configurations that would be rejected:
- Missing required fields (`agent.name`, `agent.slug`, `agent.model`, `agent.instructions.system`)
- `approval_required` contains capabilities not in `capabilities.tools`
- Extra fields beyond the defined schema (forbidden by `extra="forbid"`)
- String constraints violations (length, pattern, range)
- Invalid model provider format