from debug_table import DebugTable
import numpy as np

table = DebugTable(("^12", ">12"), ("^20", "<20.16f"), ("^20", "<20.16f"))
table.header("Iteration", "Value", "Max residual")

x = np.linspace(0.0, 1.0, 21)
table.row(0, x, "")
for i in range(10):
    # Parallel fixed-point iteration for finding cos(x) = x
    x_last = x
    x = np.cos(x)
    table.row(i + 1, x, abs(x_last - x).max())
