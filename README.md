# debug_table
Easily pretty-print runtime data in nested tables.

Designed especially for numerical algorithms, where it's convenient to only change one value to get a higher or lower level of detail in the debug output.

For even simpler code to do the same without nesting, check out [this GitHub Gist](https://gist.github.com/TrulsHenriksson/dc7a5b3dfc40693095255cfbcef9fde6).

## Basic example

Consider the minimal example from `examples/runaway_process.py`. We want to illustrate a runaway process by printing a table of the values in each iteration.
```python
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
```
This produces:
```
 Iteration ┃        Value        
━━━━━━━━━━━╋━━━━━━━━━━━━━━━━━━━━━
         0 ┃                    2
         1 ┃                    4
         2 ┃                   16
         3 ┃                  256
         4 ┃                65536
         5 ┃           4294967296
         6 ┃    1.84467440737e+19
         7 ┃    3.40282366921e+38
         8 ┃    1.15792089237e+77
         9 ┃   1.34078079299e+154
        10 ┃                  inf
```
Note that the second column is 20 characters wide and has centered strings and right-aligned values, as specified by `("^20", ">20.12g")`. The first column uses the same formatting for both strings and values, that is width 10, right-aligned, from `">10"`.

## Nested tables

For an example of nested tables, check out `examples/heron_sqrt.py`. The full code is shown below.
```python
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
```
The last two tables are nested within each other, but since the top-most table has `print_depth=2`, only the top two tables are actually printed. The output is the following.
```
   n    ┃       sqrt(n)       
━━━━━━━━╋━━━━━━━━━━━━━━━━━━━━━
        ┃                      Iteration   ┃    Approximation    
        ┃                     ━━━━━━━━━━━━━╋━━━━━━━━━━━━━━━━━━━━━
        ┃                                0 ┃ 0.5000000000000000  
        ┃                                1 ┃ 1.2500000000000000  
        ┃                                2 ┃ 1.0249999999999999  
        ┃                                3 ┃ 1.0003048780487804  
        ┃                                4 ┃ 1.0000000464611474  
        ┃                                5 ┃ 1.0000000000000011  
        ┃                                6 ┃ 1.0000000000000000  
   1    ┃ 1.0000000000000000  
        ┃                      Iteration   ┃    Approximation    
        ┃                     ━━━━━━━━━━━━━╋━━━━━━━━━━━━━━━━━━━━━
        ┃                                0 ┃ 1.0000000000000000  
        ┃                                1 ┃ 1.5000000000000000  
        ┃                                2 ┃ 1.4166666666666665  
        ┃                                3 ┃ 1.4142156862745097  
        ┃                                4 ┃ 1.4142135623746899  
        ┃                                5 ┃ 1.4142135623730949  
        ┃                                6 ┃ 1.4142135623730949  
   2    ┃ 1.4142135623730949  
(...)
```
With `print_depth=0`, nothing is printed and no computational time is wasted. With `print_depth=3`, the result is:
```
   n    ┃       sqrt(n)       
━━━━━━━━╋━━━━━━━━━━━━━━━━━━━━━
        ┃                      Iteration   ┃    Approximation    
        ┃                     ━━━━━━━━━━━━━╋━━━━━━━━━━━━━━━━━━━━━
        ┃                                0 ┃ 0.5000000000000000  
        ┃                                  ┃                     One ┃ more ┃ table ┃ just ┃ for ┃ fun
        ┃                                  ┃                     ━━━━╋━━━━━━╋━━━━━━━╋━━━━━━╋━━━━━╋━━━━
        ┃                                1 ┃ 1.2500000000000000  
        ┃                                  ┃                     One ┃ more ┃ table ┃ just ┃ for ┃ fun
        ┃                                  ┃                     ━━━━╋━━━━━━╋━━━━━━━╋━━━━━━╋━━━━━╋━━━━
(...)
```

## Tabulating arrays

Lists, tuples, and arrays are automatically printed across several lines. From `example/array.py`:
```python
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
```
Result:
```
 Iteration   ┃        Value         ┃     Max residual    
━━━━━━━━━━━━━╋━━━━━━━━━━━━━━━━━━━━━━╋━━━━━━━━━━━━━━━━━━━━━
             ┃                      ┃                     
           0 ┃ 0.0000000000000000   ┃                     
             ┃ 0.0500000000000000   ┃                     
             ┃ 0.1000000000000000   ┃                     
             ┃ 0.1500000000000000   ┃                     
             ┃ 0.2000000000000000   ┃                     
             ┃         ...          ┃                     
             ┃ 0.8500000000000001   ┃                     
             ┃ 0.9000000000000000   ┃                     
             ┃ 0.9500000000000001   ┃                     
             ┃ 1.0000000000000000   ┃                     
             ┃                      ┃                     
           1 ┃ 1.0000000000000000   ┃ 1.0000000000000000  
             ┃ 0.9987502603949663   ┃                     
             ┃ 0.9950041652780258   ┃                     
             ┃ 0.9887710779360422   ┃                     
             ┃ 0.9800665778412416   ┃                     
             ┃         ...          ┃                     
             ┃ 0.6599831458849821   ┃                     
             ┃ 0.6216099682706644   ┃                     
             ┃ 0.5816830894638835   ┃                     
             ┃ 0.5403023058681398   ┃                     
(...)
```
Containers longer than 10 elements are written with `...` between the beginning and end. To change this number, subclass `DebugTable` and override the `max_lines_per_row` attribute.

The style of the table separators can also be changed by overriding class attributes.