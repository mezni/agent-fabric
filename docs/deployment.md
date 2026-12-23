
# Agent Fabric Deployment

## Local Development

The initial environment runs on Linux.

Docker Compose manages infrastructure services.

## Infrastructure

- PostgreSQL
- RabbitMQ

## Application Processes

- FastAPI backend
- React frontend

## Configuration

Environment-specific settings are supplied
through environment variables.

Secrets must never be committed to Git.

## Future Production Deployment

Azure deployment will be introduced after
the local platform is validated.

Planned integrations:

- Microsoft Entra ID
- Azure Key Vault
- Azure OpenAI
- Azure DevOps
- Azure infrastructure services

