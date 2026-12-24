# Jagadish-system-design-deep-python-threading-gil-lab

By Aventure Cloud

## Python Threading and the GIL

A locked counter that stays exact under real threads, a deterministic step-by-step simulation of how an unlocked read-modify-write loses updates, thread-pool task execution, and a bounded producer/consumer queue. NorthHarvest order counters are the fictional example.

All data is fictional (NorthHarvest) and offline. Standard library only;
no keys, no live services.

## Run it

```bash
python3 scripts/demo.py
python3 scripts/eval_gate.py
uv run --with pytest python -m pytest -q
```

The demo prints the real behaviour of the code. The evaluation gate checks
that behaviour and prints PASS only when every check holds.

## Layout

- `threading_gil/core.py` — the implementation
- `tests/test_core.py` — the test suite
- `scripts/demo.py` — runnable demonstration
- `scripts/eval_gate.py` — evaluation gate

## Honest limits

Real threads run, but every assertion is on exact final values or sorted results, never on timing. The race is shown with a deterministic interleaving simulation because a real race is, by nature, not reproducible on demand. The GIL discussion is a model: threads help most when work waits on I/O.
