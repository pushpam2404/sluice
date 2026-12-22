"""Strip outer whitespace from string values in selected input columns.

Set columns = ["status", "email"] to limit value changes. Set trim_headers = true
to strip all column names after matching the original names.
"""

from sluice.context import Row, RunContext
from sluice.errors import StepError

NAME = "trim_whitespace"
DESCRIPTION = "Trim string values in all or selected columns and optionally trim headers."


def run(rows: list[Row], options: dict, ctx: RunContext) -> list[Row]:
    columns = options.get("columns")
    if columns is not None and (
        not isinstance(columns, list) or not all(isinstance(c, str) for c in columns)
    ):
        raise StepError(
            "'columns' must be a list of names", step=NAME, hint='try columns = ["status"]'
        )
    headers = options.get("trim_headers", False)
    if not isinstance(headers, bool):
        raise StepError(
            "'trim_headers' must be a boolean", step=NAME, hint="use trim_headers = true or false"
        )

    selected = None if columns is None else set(columns)
    changed = 0
    result = []
    for number, row in enumerate(rows, start=1):
        clean: Row = {}
        for name, value in row.items():
            key = name.strip() if headers and isinstance(name, str) else name
            if key in clean:
                raise StepError(
                    f"trimming headers creates duplicate column {key!r}",
                    step=NAME,
                    row=number,
                    hint="rename the conflicting columns or set trim_headers = false",
                )
            if isinstance(value, str) and (selected is None or name in selected):
                stripped = value.strip()
                if stripped != value:
                    changed += 1
                value = stripped
            clean[key] = value
        result.append(clean)
    ctx.count("values_trimmed", changed)
    return result
