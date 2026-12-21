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
    max_lines_per_row: int = 10  # How many elements to print from a sequence at most (at least 2)

    def __init__(
        self,
        *col_formats: tuple[str, str] | str,
        print_depth: int = 1 << 31,  # Practically infinite
        file=None,
        indent: str = "",
    ):
        """Class for printing nested debug output tables.

        Parameters
        ----------
        col_formats : tuple[str, str] or str
            Tuples of formats for strings and floats respectively. Used
            in f-strings like `f"{header:{format}}"`, so should consist
            of a full format specification, without the fill part. See
            https://docs.python.org/3/library/string.html#format-specification-mini-language.
        print_depth : int (default: infinite)
            How many nested tables to display, including this one.
        file : SupportsWrite or None
            File to write the table to.
        indent : str (default: "")
            What to prefix the table with.
        """
        self.col_formats = [(fmt, fmt) if isinstance(fmt, str) else fmt for fmt in col_formats]
        self.print_depth = print_depth
        self.file = file
        self.indent = indent

        self.col_sep = f"{self.vert:^{self.col_gutter}}"
        self.cross = f"{self.both:{self.horiz}^{self.col_gutter}}"
        self.empty_row = self.col_sep.join(f"{'': {fmt}}" for fmt, _ in self.col_formats)
        self.divider_row = self.cross.join(f"{'':{self.horiz}{fmt}}" for fmt, _ in self.col_formats)

    def nest(self, *col_formats: tuple[str, str] | str) -> DebugTable:
        """Create a table nested within this one.

        Parameters
        ----------
        col_formats : tuple[str, str] or str
            Tuples of formats for strings and floats respectively. Used
            in f-strings like `f"{header:{format}}"`, so should consist
            of a full format specification, without the fill part. See
            https://docs.python.org/3/library/string.html#format-specification-mini-language.
        """
        return self.__class__(
            *col_formats,
            print_depth=self.print_depth - 1,
            file=self.file,
            indent=self.indent + self.empty_row,
        )

    @limit_print_depth
    def header(self, *headers: str):
        """Print a header row with divider below.

        Uses the string formats (first in the tuples of `self.col_formats`)
        to format the headers.
        """
        print(
            self.indent
            + self.col_sep.join(
                f"{header:{fmt}}" for header, (fmt, _) in zip(headers, self.col_formats)
            ),
            file=self.file,
        )
        print(self.indent + self.divider_row, file=self.file, flush=True)

    def _split_value(self, value: Any, str_fmt: str, val_fmt: str, num_lines: int) -> Iterable[str]:
        lines_left = num_lines
        if isinstance(value, str):
            yield f"{value:{str_fmt}}"
            lines_left -= 1
        elif is_sequence(value):
            if len(value) <= self.max_lines_per_row:
                yield from (f"{el:{val_fmt}}" for el in value)
                lines_left -= len(value)
            else:
                yield from (f"{el:{val_fmt}}" for el in value[: num_lines // 2])
                yield f"{'...':{str_fmt}}"
                yield from (f"{el:{val_fmt}}" for el in value[-((num_lines - 1) // 2) :])
                lines_left = 0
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

        Uses the float formats (second in the tuples of
        `self.col_formats`) to format the values.
        """
        num_lines = min(
            self.max_lines_per_row,
            max(
                len(value) if not isinstance(value, str) and hasattr(value, "__len__") else 1
                for value in values
            ),
        )

        # Print an empty row between arrays
        if num_lines > 1:
            print(self.indent + self.empty_row, file=self.file)
        for line_strings in zip(*(
            self._split_value(value, *col_format, num_lines)
            for value, col_format in zip(values, self.col_formats)
        )):
            print(self.indent + self.col_sep.join(line_strings), file=self.file, flush=True)


class DebugTableAscii(DebugTable):
    vert = "|"
    horiz = "-"
    both = "+"
