from debug_table import DebugTable

table = DebugTable(("^11", ">11"), ("^18", "<18.12g"), ("^14", "<14.6e"))


def fixedpoint_root_finder(f, x0, *, rtol=1e-8, atol=1e-14, max_iterations=100):
    """Find a root of `f` using fixed-point iteration."""
    x = x0
    fx = f(x)
    residual = abs(fx - x)
    convergence_tolerance = rtol * residual + atol

    table.header("Iteration", "x value", "Residual norm")
    table.row(0, x, residual)

    for i in range(max_iterations):
        x = fx
        fx = f(x)
        residual = abs(fx - x)

        table.row(i + 1, x, residual)

        if residual < convergence_tolerance:
            break
    else:
        raise RuntimeError("Did not converge")

    return x


if __name__ == "__main__":
    import math

    # Solve for Dottie's number, x == cos(x)
    dotties_number = fixedpoint_root_finder(f=math.cos, x0=1.0)
