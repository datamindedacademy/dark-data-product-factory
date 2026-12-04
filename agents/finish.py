"""Ends a station's run as soon as its last tool says OK, so the model spends no extra turn on a summary.

A summary is read by nothing on the line (the next station reads files, not text), and that turn sends
the whole conversation to the model again. Set LINE_SUMMARY=1 to get the summary back when debugging.
"""

import os

from agno.exceptions import StopAgentRun


def finish(result: str) -> str:
    """Return `result` for a summary when LINE_SUMMARY=1; otherwise stop the run here."""
    if os.environ.get("LINE_SUMMARY") == "1":
        return result + "\n\nWrite a short summary of what you did."
    raise StopAgentRun(result)
