from uuid import uuid4

from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from agent_fabric.db.base import Base
from agent_fabric.domain.models import Client, Membership, Team, TeamMembership, User


def test_core_domain_tables_create_and_relationships_work() -> None:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        client = Client(name="Example Client", slug="example")
        user = User(email="architect@example.com", display_name="Architect")
        team = Team(client=client, name="Platform", slug="platform")
        membership = Membership(client=client, user=user)
        membership.team_memberships.append(TeamMembership(team=team))
        session.add_all([client, user, team, membership])
        session.commit()
        assert membership.client.slug == "example"
        assert membership.user.email == "architect@example.com"
        assert membership.team_memberships[0].team.slug == "platform"
    engine.dispose()


def test_client_slug_is_unique() -> None:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add_all([Client(name="One", slug="same"), Client(name="Two", slug="same")])
        try:
            session.commit()
        except IntegrityError:
            session.rollback()
        else:
            raise AssertionError("Duplicate client slug should violate the unique constraint")
    engine.dispose()
