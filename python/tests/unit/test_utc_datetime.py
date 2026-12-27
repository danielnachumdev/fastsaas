"""Unit tests for UTCDateTime round-tripping (no DB required)."""

from datetime import UTC, datetime, timedelta, timezone

from fastsaas.utc_datetime import UTCDateTime


class TestUTCDateTime:
    def setup_method(self) -> None:
        self.column = UTCDateTime()

    def test_bind_naive_becomes_utc(self) -> None:
        naive = datetime(2026, 1, 2, 3, 4, 5)
        bound = self.column.process_bind_param(naive, None)
        assert bound is not None and bound.tzinfo is UTC

    def test_bind_aware_converts_to_utc(self) -> None:
        aware = datetime(2026, 1, 2, 3, 4, 5, tzinfo=timezone(timedelta(hours=3)))
        bound = self.column.process_bind_param(aware, None)
        assert bound == datetime(2026, 1, 2, 0, 4, 5, tzinfo=UTC)

    def test_result_naive_gets_utc(self) -> None:
        read = self.column.process_result_value(datetime(2026, 1, 2, 3, 4, 5), None)
        assert read is not None and read.tzinfo is UTC

    def test_none_passes_through_both_ways(self) -> None:
        assert self.column.process_bind_param(None, None) is None
        assert self.column.process_result_value(None, None) is None
