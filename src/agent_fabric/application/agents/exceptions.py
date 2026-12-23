class AgentApplicationError(Exception):
    pass


class AgentNotFoundError(AgentApplicationError):
    pass


class AgentAlreadyExistsError(AgentApplicationError):
    pass


class AgentDraftNotFoundError(AgentApplicationError):
    pass


class AgentVersionNotFoundError(AgentApplicationError):
    pass


class AgentDraftConflictError(AgentApplicationError):
    pass


class AgentPublicationError(AgentApplicationError):
    pass


class AgentArchivedError(AgentApplicationError):
    pass
