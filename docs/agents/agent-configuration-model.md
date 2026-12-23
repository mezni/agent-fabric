# Agent Configuration Model

## Overview

The Agent Configuration Model defines the behavioral configuration for agents within the Agent Registry. It describes **requirements**, not permissions. Actual authorization is decided by the Tool Execution Gateway independently.

## Configuration Structure

```yaml
api_version: agent-fabric/v1

agent:
  name: code-reviewer
  description: Reviews source code and identifies defects.

model:
  provider: openai
  model: configured-model
  temperature: 0.1

instructions:
  system: |
    Review the provided source code.
    Identify correctness, security, and maintainability issues.

capabilities:
  tools:
    - github.pull_request.read
    - github.repository.read

execution:
  max_iterations: 10
  timeout_seconds: 300

security:
  approval_required:
    - github.pull_request.write
```

## Important Distinctions

### capabilities.tools declares requirements
- **Does not grant execution permission**
- Tool execution permission is granted by the **Tool Execution Gateway**
- The registry only declares what the agent **needs**

### approval_required declares an approval requirement
- Marks which tool actions require approval
- Does **not** automatically grant or deny permission
- Enforcement is by the execution runtime

### Credentials are never embedded
- Credentials are referenced through the **secret-management abstraction**
- Provider/model references must be validated against configured gateways
- Actual credentials are resolved at runtime from secret stores

### Tenant identity is supplied by trusted execution context
- The definition does not contain tenant information
- Tenant is supplied by the authentication/authorization middleware
- This enables runtime-independent agent specifications

### Provider/model references must be validated
- Against configured LLM gateways
- Validation occurs at deployment time, not definition time
- Invalid references are caught during publishing

## Configuration Fields

### `api_version`
- Format: `agent-fabric/v1`
- Identifies the configuration schema version

### `agent.name`
- Human-readable agent name
- Used for display and identification

### `agent.description`
- Description of the agent's purpose and behavior

### `model.provider`
- LLM provider name (e.g., `openai`, `anthropic`, `azure`)

### `model.model`
- Specific model name within the provider

### `model.temperature`
- Sampling temperature (0.0 to 2.0 typical)
- Controls randomness in model output

### `model.max_tokens`
- Maximum tokens to generate
- Limits output length

### `instructions.system`
- System prompt injected into the LLM call
- Defines the agent's role and objectives

### `capabilities.tools`
- List of tool capabilities the agent declares needing
- Format: tool names or qualified tool names
- **Does not grant permission** to use these tools

### `execution.max_iterations`
- Maximum number of agent reasoning iterations
- Prevents infinite loops

### `execution.timeout_seconds`
- Maximum execution time in seconds
- Prevents runaway executions

### `security.approval_required`
- List of tool actions that require explicit approval
- Each entry is a tool capability/name
- Enforced by the execution runtime, not the registry

## Validation

Configurations are validated using Pydantic v2:

- Model provider and model name are required if model is specified
- max_iterations must be a positive integer
- timeout_seconds must be a positive integer
- approval_required must be a list if present
- Invalid configurations raise `AgentConfigurationValidationError`

## Serialization

Configurations can be serialized to/from YAML or JSON for:
- Storage in PostgreSQL (JSON columns)
- Loading from definition files
- API transmission

The `AgentConfiguration` value object handles serialization via `_to_dict()` and class methods.