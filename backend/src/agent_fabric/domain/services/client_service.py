from agent_fabric.domain.models.client import Client
from agent_fabric.domain.repositories.client_repository import ClientRepository


class ClientService:
    def __init__(self, repository: ClientRepository) -> None:
        self.repository = repository

    async def create_client(self, *, name: str, slug: str) -> Client:
        normalized_slug = slug.strip().lower()
        if not normalized_slug or not name.strip():
            raise ValueError("Client name and slug are required.")
        if await self.repository.get_by_slug(normalized_slug):
            raise ValueError("A client with this slug already exists.")
        client = Client(name=name.strip(), slug=normalized_slug)
        return await self.repository.add(client)
