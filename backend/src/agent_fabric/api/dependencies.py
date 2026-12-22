from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from agent_fabric.db.session import get_db_session

DatabaseSession = Annotated[AsyncSession, Depends(get_db_session)]
