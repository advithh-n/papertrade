import json
import uuid
from datetime import datetime
from decimal import Decimal
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.infrastructure.persistence.models import EventStoreModel
from app.domain.events import DomainEvent


class DecimalEncoder(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, Decimal):
            return str(o)
        if isinstance(o, (datetime,)):
            return o.isoformat()
        if isinstance(o, uuid.UUID):
            return str(o)
        return super().default(o)


class PostgresEventStore:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def append(self, aggregate_id: uuid.UUID, event: DomainEvent) -> None:
        result = await self.session.execute(
            select(EventStoreModel)
            .where(EventStoreModel.aggregate_id == aggregate_id)
            .order_by(EventStoreModel.version.desc())
            .limit(1)
        )
        last = result.scalar_one_or_none()
        version = (last.version + 1) if last else 1
        payload = {k: v for k, v in event.__dict__.items() if k not in ("event_id", "occurred_at")}
        m = EventStoreModel(
            aggregate_id=aggregate_id,
            event_type=type(event).__name__,
            payload=json.loads(json.dumps(payload, cls=DecimalEncoder)),
            version=version,
            created_at=event.occurred_at,
        )
        self.session.add(m)
        await self.session.commit()

    async def get_events(self, aggregate_id: uuid.UUID) -> list[dict]:
        result = await self.session.execute(
            select(EventStoreModel)
            .where(EventStoreModel.aggregate_id == aggregate_id)
            .order_by(EventStoreModel.version)
        )
        return [
            {"id": str(e.id), "event_type": e.event_type, "payload": e.payload,
             "version": e.version, "created_at": e.created_at.isoformat()}
            for e in result.scalars().all()
        ]

    async def get_all_events(self, event_type: str | None = None, limit: int = 100) -> list[dict]:
        q = select(EventStoreModel).order_by(EventStoreModel.created_at.desc()).limit(limit)
        if event_type:
            q = q.where(EventStoreModel.event_type == event_type)
        result = await self.session.execute(q)
        return [
            {"id": str(e.id), "aggregate_id": str(e.aggregate_id),
             "event_type": e.event_type, "payload": e.payload,
             "version": e.version, "created_at": e.created_at.isoformat()}
            for e in result.scalars().all()
        ]
