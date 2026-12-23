
# Agent Fabric Architecture

## 1. Architectural Style

Agent Fabric follows a modular architecture based on
Hexagonal Architecture (Ports and Adapters).

The platform separates:

- Core business logic
- Application execution
- Infrastructure adapters
- External integrations

## 2. Architectural Principles

### Provider Independence

Core business logic must not depend directly on
external infrastructure or technology providers.

### Controlled Execution

Agents cannot authorize their own tool execution.
Every protected operation must pass through
centralized authorization.

### Security by Design

Identity, tenant isolation, secrets management
and auditing are foundational capabilities.

### Extensibility

New LLM providers, tools and enterprise integrations
must be introduced through adapters.

## 3. Main Architectural Components

- Control Plane
- Execution Plane
- Agent Registry
- Workflow Orchestrator
- Agent Runtime
- LLM Gateway
- Tool Execution Gateway
- Identity and Policy Services
- Observability and Audit

## 4. Initial Implementation

The initial implementation uses a modular monolith
for the backend, with independently deployable
workers introduced as required.

