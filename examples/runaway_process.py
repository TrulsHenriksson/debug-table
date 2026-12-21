from debug_table import DebugTable

table = DebugTable(
    ">10",  # String and number format
    ("^20", ">20.12g"),  # (String format, number format)
)

x = 2.0
table.header("Iteration", "Value")  # Print header row
table.row(0, x)  # Print first value row
for i in range(10):
    x *= x
    table.row(i + 1, x)  # Print subsequent value rows
