from __future__ import annotations
from typing import Protocol, Sequence
from uuid import UUID
from ..events import DomainEvent


class EventStore(Protocol):
    async def append(self, aggregate_id: UUID, event: DomainEvent) -> None: ...
    async def get_events(self, aggregate_id: UUID) -> Sequence[DomainEvent]: ...
    async def get_all_events(self, event_type: str | None = None, limit: int = 100) -> Sequence[dict]: ...
