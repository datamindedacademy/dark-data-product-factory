"""Brussels DST: winter +1 h, summer +2 h vs UTC."""

from __future__ import annotations

import duckdb

from factory.timezone_local import local_ts_expr


def test_brussels_hour_jan_vs_jul() -> None:
    ts = local_ts_expr("ts")
    con = duckdb.connect()
    jan = con.execute(
        f"select hour({ts}) from (select '2025-01-15 12:00:00'::varchar as ts) t"
    ).fetchone()[0]
    jul = con.execute(
        f"select hour({ts}) from (select '2025-07-15 12:00:00'::varchar as ts) t"
    ).fetchone()[0]
    assert jan == 13
    assert jul == 14