"""Threading, locks, and a deterministic lost-update simulation.

Fictional NorthHarvest data, offline, standard library only.
"""
import queue
import threading
from concurrent.futures import ThreadPoolExecutor


class LockedCounter:
    """Counter whose increment is one atomic step under a lock."""

    def __init__(self):
        self._value = 0
        self._lock = threading.Lock()

    def increment(self, by=1):
        with self._lock:
            self._value += by
            return self._value

    @property
    def value(self):
        with self._lock:
            return self._value


def run_locked_increments(threads=8, per_thread=500):
    counter = LockedCounter()

    def worker():
        for _ in range(per_thread):
            counter.increment()

    pool = [threading.Thread(target=worker) for _ in range(threads)]
    for t in pool:
        t.start()
    for t in pool:
        t.join()
    return counter.value


def simulate_lost_update(increments_per_thread=1):
    """Deterministic interleaving of two unlocked increments.

    Each increment is read -> add -> write. Both threads read the same
    starting value before either writes, so one update is lost. Returns
    (final_value, expected_value). This is a simulation of the schedule,
    labelled as such; it does not rely on a real race happening.
    """
    shared = 0
    for _ in range(increments_per_thread):
        read_a = shared
        read_b = shared
        shared = read_a + 1
        shared = read_b + 1
    return shared, 2 * increments_per_thread


def simulate_locked_interleaving(increments_per_thread=1):
    """Same schedule, but each increment completes before the next starts."""
    shared = 0
    for _ in range(increments_per_thread):
        shared += 1
        shared += 1
    return shared, 2 * increments_per_thread


def pool_map(fn, items, workers=4):
    """Thread-pool map; results come back in input order."""
    with ThreadPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(fn, items))


def price_orders(orders, workers=4):
    """Price fictional orders in a pool; total is order-independent."""
    def line_total(order):
        return order["qty"] * order["unit_price_cents"]
    totals = pool_map(line_total, orders, workers=workers)
    return {"line_totals_cents": totals, "grand_total_cents": sum(totals)}


def producer_consumer(items, capacity=3, consumers=2):
    """Bounded queue: producers block when full, consumers drain it.

    Returns the sorted consumed items so the result is deterministic
    regardless of which consumer took which item.
    """
    q = queue.Queue(maxsize=capacity)
    consumed = []
    lock = threading.Lock()
    sentinel = object()

    def consumer():
        while True:
            item = q.get()
            try:
                if item is sentinel:
                    return
                with lock:
                    consumed.append(item)
            finally:
                q.task_done()

    threads = [threading.Thread(target=consumer) for _ in range(consumers)]
    for t in threads:
        t.start()
    for item in items:
        q.put(item)
    for _ in range(consumers):
        q.put(sentinel)
    for t in threads:
        t.join()
    return sorted(consumed)


def gil_guidance(work_kind):
    """Rule-of-thumb model, not a measurement."""
    table = {
        "io-wait": ("threads help", "waiting releases the GIL, so waits overlap"),
        "cpu-python": ("threads do not speed this up",
                       "pure-Python compute serialises on the GIL; use processes"),
        "cpu-native": ("threads may help",
                       "some native libraries release the GIL during compute"),
    }
    if work_kind not in table:
        raise ValueError(f"unknown work kind: {work_kind}")
    return table[work_kind]


def northharvest_orders():
    return [
        {"sku": "NH-OATS-1KG", "qty": 3, "unit_price_cents": 499},
        {"sku": "NH-HONEY-500G", "qty": 2, "unit_price_cents": 899},
        {"sku": "NH-FLOUR-5KG", "qty": 1, "unit_price_cents": 1250},
        {"sku": "NH-JAM-300G", "qty": 4, "unit_price_cents": 375},
    ]
