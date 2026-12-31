"""
Host-test setup: prepend ``lib/`` so ``import display.<submodule>``,
``import buttons``, and ``import planetx`` resolve without an editable install.

Most tests exercise pure sub-modules (``_constants``, ``bitmap_codec``,
``geometry``, ``icons``, ``font_makecode_5``) plus the button dispatcher
with a fake EventQueue. ``display.__init__`` guards the core import with a
check of the interpreter name (``sys.implementation.name``), so package
initialisation succeeds on CPython.
``test_display_core_host.py`` is the exception: it installs stubs for the
duration of each test and removes them again, so ``board`` and
``display.core`` are not left in ``sys.modules``.
"""

import asyncio
import pathlib
import sys
import types

import pytest

# Board deploy ("CP Copy Libs to Board") copies the whole lib/ folder verbatim
# -- there is no ignore-file mechanism in the sync extension (verified against
# its own source + docs, 2026-09-11; a folder-level ignore convention does not
# exist for it). Stop pytest's import machinery from littering lib/ with
# __pycache__/*.pyc that would otherwise ride along onto the ~960 KiB CIRCUITPY
# volume. Must be set before the lib/* imports below (and before test
# collection imports lib.* modules).
sys.dont_write_bytecode = True

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "lib"))

# ``lib/adafruit_ticks.mpy`` does not import on the host. The display tests install
# their own stub for one test and then restore this one. A frozen clock is enough
# for holds of at most 47 ms, which is the only hold these driver tests use.
if "adafruit_ticks" not in sys.modules:
    _period = 1 << 29
    _max = _period - 1
    _half = _period // 2
    _ticks = types.ModuleType("adafruit_ticks")
    _ticks.ticks_ms = lambda: 0
    def _ticks_add(base, delta):
        # Same rule as the real ``adafruit_ticks.ticks_add``: a delta of 2**28 ms or more raises, as it does on the board.
        if not -_half < delta < _half:
            raise OverflowError("ticks interval overflow")
        return (base + delta) % _period
    _ticks.ticks_add = _ticks_add
    def _ticks_diff(later, earlier):
        diff = (later - earlier) & _max
        return ((diff + _half) & _max) - _half
    _ticks.ticks_diff = _ticks_diff
    sys.modules["adafruit_ticks"] = _ticks


@pytest.fixture
def sleep_ms_shim():
    """Install ``asyncio.sleep_ms`` for one test, then remove it.

    Host CPython has no ``asyncio.sleep_ms``. The stand-in awaits
    ``asyncio.sleep(ms / 1000)``, so a pump waiting ``_POLL_MS`` parks and
    can be cancelled. Opt-in: a test requests this fixture.
    ``test_display_core_host.py`` saves and restores ``asyncio.sleep_ms``
    itself; an autouse shim would be the object that file saves.
    """

    recorded = []

    async def sleep_ms(ms):
        recorded.append(ms)
        await asyncio.sleep(ms / 1000)

    had_sleep_ms = hasattr(asyncio, "sleep_ms")
    previous = getattr(asyncio, "sleep_ms", None)
    asyncio.sleep_ms = sleep_ms
    try:
        yield recorded
    finally:
        if had_sleep_ms:
            asyncio.sleep_ms = previous
        else:
            del asyncio.sleep_ms


@pytest.fixture(autouse=True)
def _free_the_nezha2_motor_ports():
    """A test that creates a real ``PlanetXSmartMotor`` claims its port and creates the motor controller object of the bus.
    Free all four ports and drop the controller objects around every test."""
    import planetx.motor
    from planetx import Nezha2

    ports = (Nezha2.M1, Nezha2.M2, Nezha2.M3, Nezha2.M4)
    gpio = (Nezha2.J1, Nezha2.J2, Nezha2.J3, Nezha2.J4)
    for port in ports:
        port.in_use = False
    for jack in gpio:
        jack.release_jack()
    planetx.motor._controllers.clear()  # a motor controller object keeps its pause stamps; each test starts without one
    yield
    for port in ports:
        port.in_use = False
    for jack in gpio:
        jack.release_jack()
    planetx.motor._controllers.clear()
