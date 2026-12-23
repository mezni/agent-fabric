# Agent Configuration Loading

## Purpose

Agent Fabric supports importing and exporting agent definitions in YAML
and JSON formats.

## Architecture

The AgentConfigLoader application port abstracts serialization formats.

The YAML/JSON adapter:
1. Checks payload size and encoding.
2. Parses the selected format safely.
3. Rejects duplicate keys and unsupported YAML constructs.
4. Ensures the root is an object.
5. Delegates semantic validation to AgentConfigValidator.
6. Returns normalized configuration.

The loader does not persist configurations or execute agents.

## Security

- YAML uses SafeLoader.
- Custom YAML tags are rejected.
- Anchors and aliases are rejected.
- Multiple YAML documents are rejected.
- Duplicate JSON and YAML keys are rejected.
- Non-standard JSON numeric values are rejected.
- Payload size is limited to 256 KB.
- Configuration must be UTF-8.
- Unknown schema fields are rejected.
- Secrets are never resolved by the loader.
- Tool declarations are requirements, not permissions.

## Import workflow

1. API receives configuration content.
2. API applies request size limits.
3. Loader parses and validates the content.
4. Registry application service creates or updates a draft.
5. Publication remains a separate operation.

## Export workflow

1. Registry retrieves a draft or immutable version.
2. Loader validates the stored configuration.
3. Loader serializes it into the requested format.
4. API returns the serialized content.

## Supported formats

- YAML
- JSON

The format is explicitly selected by the caller. File extensions are not
used as a security or format-validation mechanism.
