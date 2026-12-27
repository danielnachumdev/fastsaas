"""SQLAlchemy column type that always round-trips timezone-aware UTC.

Extracted from waymark (``waymark.db.utc_datetime``): SQLite has no timezone
storage, ``DateTime(timezone=True)`` drops the offset on write and returns
naive values on read.
"""

from datetime import UTC, datetime

from sqlalchemy import DateTime
from sqlalchemy.engine.interfaces import Dialect
from sqlalchemy.types import TypeDecorator


class UTCDateTime(TypeDecorator[datetime]):
    """Timestamp column that always round-trips as timezone-aware UTC.

    Binding converts to UTC first so offsets are not silently discarded;
    reading re-attaches UTC. Compare against ``datetime.now(UTC)`` directly —
    no per-service ``_as_utc`` helpers.
    """

    impl = DateTime(timezone=True)
    cache_ok = True

    def process_bind_param(self, value: datetime | None, dialect: Dialect) -> datetime | None:
        return None if value is None else self.normalize(value)

    def process_result_value(
        self, value: datetime | None, dialect: Dialect
    ) -> datetime | None:
        return None if value is None else self.normalize(value)

    @staticmethod
    def normalize(value: datetime) -> datetime:
        """Treat naive values as UTC; convert aware values to UTC."""
        if value.tzinfo is None:
            return value.replace(tzinfo=UTC)
        return value.astimezone(UTC)
