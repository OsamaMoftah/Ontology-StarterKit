# What the columns mean

`services.csv`, one service per row

- `id`: short name of the service. `name`: its full name.
- `owner`: the team responsible for the service.
- `launched`: the day it went live.
- `tier`: how critical it is. 1 is the most critical and 3 the least.
- `runs_on`: the cluster that hosts it.

`products.csv`, one product per row, separated by semicolons

- `sku`: article number, as text. `product`: its name.
- `supplier`: the company we buy it from.
- `unit price`: price for one, in euros.
- `qty_oh`: quantity on hand, in the warehouse now.
- `rl`: reorder level. Order more when the quantity on hand is below it.
- `eol`: end of life, the last day we sell it. Only set for products being phased out.
