import pytest
from threading_gil.core import (LockedCounter, run_locked_increments,
    simulate_lost_update, simulate_locked_interleaving, pool_map,
    price_orders, producer_consumer, gil_guidance, northharvest_orders)

def test_locked_counter_single_thread():
    c = LockedCounter()
    c.increment(); c.increment(5)
    assert c.value == 6

def test_locked_counter_exact_under_threads():
    assert run_locked_increments(threads=8, per_thread=500) == 4000

def test_locked_counter_exact_other_shape():
    assert run_locked_increments(threads=4, per_thread=250) == 1000

def test_lost_update_simulation_loses_half():
    final, expected = simulate_lost_update(100)
    assert (final, expected) == (100, 200)

def test_lost_update_single_round():
    assert simulate_lost_update(1) == (1, 2)

def test_locked_interleaving_loses_nothing():
    assert simulate_locked_interleaving(100) == (200, 200)

def test_pool_map_preserves_input_order():
    assert pool_map(lambda x: x * x, [5, 3, 9, 1]) == [25, 9, 81, 1]

def test_pool_map_empty():
    assert pool_map(lambda x: x, []) == []

def test_pool_map_propagates_errors():
    def boom(x):
        raise ValueError("bad sku")
    with pytest.raises(ValueError):
        pool_map(boom, [1])

def test_price_orders_totals():
    r = price_orders(northharvest_orders())
    assert r["line_totals_cents"] == [1497, 1798, 1250, 1500]
    assert r["grand_total_cents"] == 6045

def test_price_orders_worker_count_independent():
    orders = northharvest_orders()
    assert price_orders(orders, workers=1) == price_orders(orders, workers=4)

def test_producer_consumer_all_items():
    items = list(range(50))
    assert producer_consumer(items, capacity=3, consumers=3) == items

def test_producer_consumer_empty():
    assert producer_consumer([], capacity=2, consumers=2) == []

def test_producer_consumer_strings():
    items = ["oats", "honey", "flour", "jam", "rice"]
    assert producer_consumer(items) == sorted(items)

def test_gil_guidance_io():
    verdict, _ = gil_guidance("io-wait")
    assert verdict == "threads help"

def test_gil_guidance_cpu_python():
    verdict, _ = gil_guidance("cpu-python")
    assert "do not speed" in verdict

def test_gil_guidance_native():
    verdict, _ = gil_guidance("cpu-native")
    assert verdict == "threads may help"

def test_gil_guidance_unknown_rejected():
    with pytest.raises(ValueError):
        gil_guidance("magic")

def test_counter_increment_returns_new_value():
    c = LockedCounter()
    assert c.increment() == 1
    assert c.increment(9) == 10

def test_pool_map_many_items_exact():
    items = list(range(200))
    assert pool_map(lambda x: x + 1, items, workers=8) == [x + 1 for x in items]
