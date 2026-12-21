from debug_table import DebugTable


outer_table = DebugTable("^7", ("^20", "<20.16f"), print_depth=2)
inner_table = outer_table.nest(("^12", ">12"), ("^20", "<20.16f"))
innerest_table = inner_table.nest("^3", "^4", "^5", "^4", "^3", "^3")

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
