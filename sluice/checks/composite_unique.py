"""Check uniqueness across columns, e.g. columns = ["customer_id", "order_date"].

Missing columns are reported and that row is skipped. Explicit nulls participate
in comparisons so repeated incomplete keys are visible. They remain distinct
from the string "None". Other values use the same text comparison as unique.
"""

from sluice.context import Row, RunContext
from sluice.errors import ConfigError

NAME = "composite_unique"
DESCRIPTION = "Fail when a combination of two or more columns repeats."


def check(rows: list[Row], options: dict, ctx: RunContext) -> list[str]:
    columns = options.get("columns")
    if (
        not isinstance(columns, list)
        or len(columns) < 2
        or not all(isinstance(c, str) and c.strip() for c in columns)
        or len(set(columns)) != len(columns)
    ):
        raise ConfigError(
            f"{NAME} needs at least two distinct column names",
            hint='columns = ["customer_id", "order_date"]',
        )

    seen: dict[tuple[str | None, ...], int] = {}
    problems: list[str] = []
    for i, row in enumerate(rows, start=1):
        missing = [c for c in columns if c not in row]
        if missing:
            problems.extend(f"row {i}: no column '{c}'" for c in missing)
            continue
        key = tuple(None if row[c] is None else str(row[c]) for c in columns)
        if key in seen:
            values = ", ".join(f"{c}={v!r}" for c, v in zip(columns, key, strict=True))
            problems.append(f"row {i}: {values} already appeared on row {seen[key]}")
        else:
            seen[key] = i
    return problems
