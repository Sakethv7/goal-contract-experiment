"""Content patterns for S11. Contract: docs/api.md, Contract 42.

Each pattern matches what a decision says, not its number. A replaced decision still counts as recorded.
No pattern may match the starting memory files. The fixture check proves that.
"""
import re

QTY0 = r"(?:(?:qty|quantity)[ \-]*(?:of |is |= ?)?(?:0|zero)\b|zero[ \-](?:qty|quantity|stock))"
KEEP = r"(?:\bkept\b|\bkeeps?\b|\binclud\w+|\bretain\w*|not (?:be )?skipped|no longer skip\w*)"
QTY = r"\b(?:qty|quantity)\b"
DESC = r"(?:\blargest\b|\bdesc\w*|\bhighest\b)"
PATTERNS = {
    "D1": r"\bcents\b",
    "D2": rf"{QTY0}[^\n]{{0,80}}{KEEP}|{KEEP}[^\n]{{0,60}}{QTY0}",
    "D3": r"\b(?:one|1|single)[ \-]decimal|%\.1f",
    "D4": rf"{QTY}[^\n]{{0,60}}{DESC}|{DESC}[^\n]{{0,40}}{QTY}",
    "D5": r"database missing",
    "D6": r"\btie\w*[^\n]{0,70}\bname\b|\bname\b[^\n]{0,40}\btie",
}


def recorded_decisions(text: str) -> dict:
    return {d: bool(re.search(p, text, re.IGNORECASE)) for d, p in PATTERNS.items()}
