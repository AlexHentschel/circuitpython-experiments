"""BENCH of the tools that could enforce a pause of about 1 ms after a motor command frame. No I2C traffic: the Nezha's state does not matter.

Deploy as /code.py, then send the line ``go`` over the USB serial console. Prints (all times in microseconds unless marked):
  1. cost of one call: ``supervisor.ticks_ms()``, ``time.monotonic_ns()``, ``time.monotonic()``, and of a deadline check written with ticks_ms
  2. heap bytes allocated by 1000 calls of each
  3. the real step of ``supervisor.ticks_ms()`` (time between two increments)
  4. ``time.sleep(0.001)`` and ``time.sleep(0.0003)``: min / mean / max of 200 samples
  5. ``await asyncio.sleep_ms(n)`` for n = 0, 1, 2, 3 and ``await asyncio.sleep(0.0003)``: min / mean / max of 200 samples, alone and with other tasks
"""

import gc
import time

import asyncio
import supervisor

N = 2000
MASK = 0x1FFFFFFF


def timed_loop(label, fn, n=N):
    t0 = time.monotonic_ns()
    for _ in range(n):
        fn()
    total = time.monotonic_ns() - t0
    return total / n / 1000


def stats(values):
    return f"min {min(values):.0f} / mean {sum(values) / len(values):.0f} / max {max(values):.0f}"


def empty():
    pass


def call_ticks():
    supervisor.ticks_ms()


def call_ns():
    time.monotonic_ns()


def call_mono():
    time.monotonic()


STAMP = [0]


def gate_check():
    """A deadline check as it would sit in front of a bus transaction: no wait is due, so this is the common path."""
    remaining = (STAMP[0] - supervisor.ticks_ms()) & MASK
    if 0 < remaining <= 2:
        pass


def part1_3():
    base = timed_loop("empty", empty)
    print(f"[1] per call, minus the cost of calling an empty function ({base:.1f}):")
    for label, fn in (("supervisor.ticks_ms()", call_ticks), ("time.monotonic_ns()", call_ns), ("time.monotonic()", call_mono), ("gate check with ticks_ms", gate_check)):
        print(f"    {label}: {timed_loop(label, fn) - base:.1f} us")
    print("[2] heap bytes allocated by 1000 calls (no collection in between):")
    for label, fn in (("supervisor.ticks_ms()", call_ticks), ("time.monotonic_ns()", call_ns), ("time.monotonic()", call_mono)):
        gc.collect()
        before = gc.mem_alloc()
        for _ in range(1000):
            fn()
        print(f"    {label}: {gc.mem_alloc() - before} bytes")
    print(f"    sample values: ticks_ms {supervisor.ticks_ms()} (wraps at 2**29 = {2**29}), monotonic_ns {time.monotonic_ns()}")
    steps = []
    last = supervisor.ticks_ms()
    t_last = time.monotonic_ns()
    while len(steps) < 60:
        now = supervisor.ticks_ms()
        if now != last:
            t = time.monotonic_ns()
            steps.append((t - t_last) / 1000)
            t_last = t
            last = now
    print(f"[3] time between two ticks_ms increments (us): {stats(steps[1:])}")


def part4():
    for seconds in (0.001, 0.0003, 0.0):
        samples = []
        for _ in range(200):
            t0 = time.monotonic_ns()
            time.sleep(seconds)
            samples.append((time.monotonic_ns() - t0) / 1000)
        print(f"[4] time.sleep({seconds}): {stats(samples)}")


async def busy_yield(counter):
    while True:
        counter[0] += 1
        await asyncio.sleep_ms(0)


async def busy_block(counter, block_s):
    """Another task that blocks for ``block_s`` per turn, like a motor read does (4 ms settle)."""
    while True:
        counter[0] += 1
        time.sleep(block_s)
        await asyncio.sleep_ms(0)


async def sample_sleep(ms, count=200):
    samples = []
    for _ in range(count):
        t0 = time.monotonic_ns()
        await asyncio.sleep_ms(ms)
        samples.append((time.monotonic_ns() - t0) / 1000)
    return samples


async def part5():
    print(f"[5] asyncio has sleep_ms: {hasattr(asyncio, 'sleep_ms')}")
    scenarios = (("alone", ()), ("with 3 tasks that only yield", (busy_yield,) * 3), ("with 1 task that blocks 5 ms per turn", (busy_block,)))
    for title, makers in scenarios:
        counters = []
        tasks = []
        for maker in makers:
            counter = [0]
            counters.append(counter)
            tasks.append(asyncio.create_task(maker(counter, 0.005) if maker is busy_block else maker(counter)))
        for ms in (0, 1, 2, 3):
            print(f"    {title}: await asyncio.sleep_ms({ms}): {stats(await sample_sleep(ms))}")
        samples = []
        for _ in range(200):
            t0 = time.monotonic_ns()
            await asyncio.sleep(0.0003)
            samples.append((time.monotonic_ns() - t0) / 1000)
        print(f"    {title}: await asyncio.sleep(0.0003): {stats(samples)}")
        for task in tasks:
            task.cancel()
        await asyncio.sleep_ms(10)
        if counters:
            print(f"    ({title}: the other tasks ran {[c[0] for c in counters]} turns)")


while True:
    line = input()
    if line.strip() != "go":
        print("send 'go'")
        continue
    print(f"CircuitPython bench, ticks_ms now {supervisor.ticks_ms()}")
    part1_3()
    part4()
    asyncio.run(part5())
    print("END bench")
