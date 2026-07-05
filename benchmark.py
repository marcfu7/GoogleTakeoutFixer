"""Benchmark helpers for GoogleTakeoutFixer."""

from contextlib import contextmanager
from time import perf_counter


class Benchmark:
    def __init__(self):
        self.timings = {}

    @contextmanager
    def timer(self, name):
        start = perf_counter()
        try:
            yield
        finally:
            elapsed = perf_counter() - start
            self.timings[name] = self.timings.get(name, 0.0) + elapsed

    def print_summary(self):
        print()
        print("Benchmark")
        print("---------")

        for name, elapsed in self.timings.items():
            print(f"{name:.<34}{elapsed:.2f}s")