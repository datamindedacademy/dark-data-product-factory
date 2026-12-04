"""Europe/Brussels local time for UTC-stamped feeds (specs/parking.md, specs/telraam.md)."""

from __future__ import annotations

LOCAL_TS_SQL = (
    "timezone('Europe/Brussels', timezone('UTC', CAST({utc} AS TIMESTAMP)))"
)


def local_ts_expr(utc_column: str) -> str:
    return LOCAL_TS_SQL.format(utc=utc_column)