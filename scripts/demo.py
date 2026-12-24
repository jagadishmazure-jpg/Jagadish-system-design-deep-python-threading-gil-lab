import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from threading_gil.core import run_locked_increments, simulate_lost_update, simulate_locked_interleaving, price_orders, northharvest_orders, gil_guidance
print(f"locked counter: 8 threads x 500 increments = {run_locked_increments(8, 500)} (exact, every run)")
final, expected = simulate_lost_update(100)
print(f"unlocked interleaving simulation: final={final} expected={expected} lost={expected-final}")
final, expected = simulate_locked_interleaving(100)
print(f"locked interleaving simulation:   final={final} expected={expected} lost={expected-final}")
r = price_orders(northharvest_orders(), workers=4)
print(f"thread-pool pricing: lines={r['line_totals_cents']} grand_total_cents={r['grand_total_cents']}")
for kind in ("io-wait", "cpu-python", "cpu-native"):
    verdict, why = gil_guidance(kind)
    print(f"GIL guidance {kind:12s} -> {verdict}: {why}")
