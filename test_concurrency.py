from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest

from store import KeyValueStore


def run_together(operations):
    # Wait until every thread is ready before any of them touches the store.
    start = Barrier(len(operations), timeout=5)

    def run(operation):
        start.wait()
        return operation()

    with ThreadPoolExecutor(max_workers=len(operations)) as pool:
        # Collect results in input order and surface any worker exceptions.
        return list(pool.map(run, operations))


def test_concurrent_increments_never_lose_updates():
    store = KeyValueStore()
    workers = 10
    increments_per_worker = 10_000

    def increment_many():
        return [store.increment("views") for _ in range(increments_per_worker)]

    batches = run_together([increment_many] * workers)

    expected = workers * increments_per_worker
    assert store.get("views") == str(expected)
    # No two callers should receive the same count, and no count should be skipped.
    counts = sorted(count for batch in batches for count in batch)
    assert counts == list(range(1, expected + 1))


def test_concurrent_deletes_have_one_winner():
    store = KeyValueStore()
    store.put("name", "Darius")

    def try_delete():
        try:
            return store.delete("name")
        except KeyError:
            return None

    results = run_together([try_delete] * 5)

    assert results.count("Darius") == 1
    assert results.count(None) == 4
    with pytest.raises(KeyError):
        store.get("name")


def test_concurrent_put_and_increment_follow_a_valid_order():
    store = KeyValueStore()
    store.put("views", "10")

    count, _ = run_together([
        lambda: store.increment("views"),
        lambda: store.put("views", "100"),
    ])

    # Either operation can go first, but put must not interrupt an increment.
    assert (count, store.get("views")) in {
        (11, "100"),   # Increment first, then overwrite.
        (101, "101"),  # Overwrite first, then increment.
    }
