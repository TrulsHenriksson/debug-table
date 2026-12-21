from functools import wraps
from typing import Any, Iterable


def is_sequence(obj) -> bool:
    return hasattr(obj, "__len__") and hasattr(obj, "__iter__") and hasattr(obj, "__getitem__")

def limit_print_depth(method):
    @wraps(method)
    def wrapper(self: DebugTable, *args, **kwargs):
        if self.print_depth <= 0:
            return
        return method(self, *args, **kwargs)

    return wrapper


class DebugTable:
    vert: str = "┃"
    horiz: str = "━"
    both: str = "╋"
    col_gutter: int = 3  # Total width between columns
    max_elements_shown: int = 10  # How many elements to print from a sequence at most

    def __init__(
        self,
        *col_formats: tuple[str, str] | str,
        parent: DebugTable | None = None,
        print_depth: int = 1 << 31,  # Practically infinite
    ):
        """Class for printing nested debug output tables.

        Parameters
        ----------
        col_formats : tuple[str, str] or str
            Tuples of formats for headers and values respectively. Used
            in f-strings like `f"{header:{format}}"`, so should consist
            of a full format specification, without the fill part. See
            https://docs.python.org/3/library/string.html#format-specification-mini-language.
        parent : DebugTable or None
            Which table to nest this table within.
        print_depth : int (default: infinite)
            How many nested tables to display, including this one.
        """
        self.col_formats = [(fmt, fmt) if isinstance(fmt, str) else fmt for fmt in col_formats]
        self.parent = parent
        self.print_depth = print_depth

        self.col_sep = f"{self.vert:^{self.col_gutter}}"
        self.cross = f"{self.both:{self.horiz}^{self.col_gutter}}"
        self.empty_row = self.col_sep.join(f"{'': {fmt}}" for fmt, _ in self.col_formats)
        self.divider_row = self.cross.join(f"{'':{self.horiz}{fmt}}" for fmt, _ in self.col_formats)
        self.indent = "" if self.parent is None else self.parent.indent + self.parent.empty_row

    def child(self, *col_formats: tuple[str, str] | str) -> DebugTable:
        """Create a table nested within this one.

        Parameters
        ----------
        col_formats : tuple[str, str] or str
            Tuples of formats for headers and values respectively. Used
            in f-strings like `f"{header:{format}}"`, so should consist
            of a full format specification, without the fill part. See
            https://docs.python.org/3/library/string.html#format-specification-mini-language.
        """
        return self.__class__(*col_formats, parent=self, print_depth=self.print_depth - 1)

    @limit_print_depth
    def header(self, *headers: str):
        """Print a header row with divider below.

        Uses the header formats (first in the tuples of `self.col_formats`)
        to format the headers. Must get a number of headers equal to
        `self.num_cols`.
        """
        print(
            self.indent
            + self.col_sep.join(f"{header:{fmt}}" for header, (fmt, _) in zip(headers, self.col_formats))
        )
        print(self.indent + self.divider_row)

    def _split_value(self, value: Any, str_fmt: str, val_fmt: str, num_lines: int) -> Iterable[str]:
        lines_left = num_lines
        if is_sequence(value):
            if len(value) <= self.max_elements_shown:
                yield from (f"{el:{val_fmt}}" for el in value)
                lines_left -= len(value)
            else:
                yield from (f"{el:{val_fmt}}" for el in value[: num_lines // 2])
                yield f"{'...':{str_fmt}}"
                yield from (f"{el:{val_fmt}}" for el in value[-((num_lines - 1) // 2) :])
                lines_left = 0
        else:
            if isinstance(value, str):
                yield f"{value:{str_fmt}}"
            else:
                yield f"{value:{val_fmt}}"
            lines_left -= 1

        if lines_left:
            empty_col = f"{'':{str_fmt}}"
            for _ in range(lines_left):
                yield empty_col

    @limit_print_depth
    def row(self, *values: Any):
        """Print a row of values.

        Uses the value formats (second in the tuples of
        `self.col_formats`) to format the values. Must get a number of
        values equal to `self.num_cols`.
        """
        num_lines = min(
            self.max_elements_shown,
            max(getattr(value, "__len__", lambda: 1)() for value in values),
        )

        # Print an empty row between arrays
        if num_lines > 1:
            print(self.indent + self.empty_row)
        for line_strings in zip(*(
            self._split_value(value, *col_format, num_lines)
            for value, col_format in zip(values, self.col_formats)
        )):
            print(self.indent + self.col_sep.join(line_strings))


class DebugTableAscii(DebugTable):
    vert = "|"
    horiz = "-"
    both = "+"


if __name__ == "__main__":
    outer_table = DebugTable("^7", ("^20", "<20.16f"), print_depth=2)
    inner_table = outer_table.child(("^12", ">12"), ("^20", "<20.16f"))
    innerest_table = inner_table.child("^3", "^4", "^5", "^4", "^3", "^3")

    outer_table.header("n", "sqrt(n)")
    for n in range(1, 10):
        # Heron's algorithm for sqrt(n)
        x = n / 2
        inner_table.header("Iteration", "Approximation")
        inner_table.row(0, x)
        for i in range(6):
            x = 0.5 * (x + n / x)

            innerest_table.header(*"One more table just for fun".split())
            inner_table.row(i + 1, x)

        outer_table.row(n, x)
