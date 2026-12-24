import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from threading_gil.core import run_locked_increments, simulate_lost_update, price_orders, northharvest_orders
assert run_locked_increments(8, 500) == 4000
assert simulate_lost_update(100) == (100, 200)
assert price_orders(northharvest_orders())["grand_total_cents"] == 6045
print("PASS threading/GIL gate: locked counter exact, lost update modelled, pool totals exact")
