from dataclasses import dataclass, field
from functools import wraps
from typing import Iterable, Sequence, Any
from itertools import chain, repeat


def repeat_last[T](values: Sequence[T]) -> Iterable[T]:
    return chain(values, repeat(values[-1]))


def require_column_count(method):
    @wraps(method)
    def wrapper(self, *args, **kwargs):
        if not hasattr(self, "num_cols") or self.num_cols is None:
            raise RuntimeError("The number of columns must be fixed before this can be used")
        return method(self, *args, **kwargs)

    return wrapper


@dataclass
class DebugTable:
    header_fmts: list[str] = field(default_factory=lambda: ["^12"])
    value_fmts: list[str] = field(default_factory=lambda: [">12.8g"])

    col_sep: str = "┃"
    row_sep: str = "━"
    intersection: str = "╋"
    col_gutter: int = 3

    # parent: DebugTable | None = None

    def __post_init__(self):
        self.sep = f"{self.col_sep:^{self.col_gutter}}"
        self.cross = f"{self.intersection:{self.row_sep}^{self.col_gutter}}"

    def header(self, *headers: str):
        # The number of columns is now known
        self.num_cols = len(headers)

        print(
            *(f"{header:{fmt}}" for header, fmt in zip(headers, repeat_last(self.header_fmts))),
            sep=self.sep,
        )
        print(self.divider_row())

    @require_column_count
    def row(self, *values: Any):
        if len(values) != self.num_cols:
            raise ValueError(f"Expected {self.num_cols} values, got {len(values)}")

        print(
            *(f"{value:{fmt}}" for value, fmt in zip(values, repeat_last(self.value_fmts))),
            sep=self.sep,
        )

    @require_column_count
    def empty_row(self):
        return self.sep.join(
            f"{'': {fmt}}" for _, fmt in zip(range(self.num_cols), repeat_last(self.header_fmts))
        )

    @require_column_count
    def divider_row(self):
        return self.cross.join(
            f"{'':{self.row_sep}{fmt}}"
            for _, fmt in zip(range(self.num_cols), repeat_last(self.header_fmts))
        )


if __name__ == "__main__":
    table = DebugTable(["^12", "^20"], [">12", "<20.16f"])

    # Heron's algorithm for sqrt(2)
    x = 1.0
    table.header("Iteration", "Value")
    table.row("", x)
    for i in range(6):
        x = 0.5 * (x + 2 / x)
        table.row(i + 1, x)
