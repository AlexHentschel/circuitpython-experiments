"""PlanetX light sensor: how bright it is, in lux.

Plug the sensor into J1 or J2 (the yellow analog ports):
```
    from planetx import Nezha2, PlanetXLightSensor

    light = PlanetXLightSensor(port=Nezha2.J1)
    print(light.lux())
```
``lux()`` measures how much light falls on the sensor. Like we say the weight of an object is 10 kg, where
"weight" is the quantity we are measuring and "kg" is the unit. For light, how bright it is is scientifically
called "illuminance", and the unit is lux (symbol ``lx``). ``0 lx`` is as dark as this sensor measures.
``100 lx`` is about a dim corridor: just enough to walk, not a good light for reading. The highest reading for
this sensor is about ``14000 lx``, full daylight out of the sun. Direct sun is brighter than this sensor can
measure, so the number stays near ``14000 lx``.
"""

from __future__ import annotations

import asyncio
import sys

try:  # CircuitPython / MicroPython have ``sys.print_exception``; CPython does not.
    from sys import print_exception as _print_exception
except ImportError:
    from traceback import print_exception as _print_exception

from .ports import Port

# ``analogio`` exists only on CircuitPython. In the test environment it is ``None``.
# A test that needs it replaces this name with a fake. Leaving it ``None`` raises ``AssertionError``.
if sys.implementation.name == "circuitpython":
    import analogio
else:
    analogio = None


def _to_lux(raw: int) -> int:
    """
    Convert an analog sensor reading to lux:
    • CircuitPython ``AnalogIn.value`` is [0…65535] (both bounds inclusive)
    • The output set (formally codomain) is [0…14000] lux (both bounds inclusive)
    """
    # ------------------------------  Convert an analog sensor reading to lux ------------------------------
    # • CircuitPython ``AnalogIn.value`` is [0…65535] (both bounds inclusive)
    # • The output set (formally codomain) is [0…14000] lux (both bounds inclusive)
    # ......................................................................................................
    # Maintainer details on the conversion formula:
    #  • Algorithmically, we reproduce the functionality of https://github.com/elecfreaks/pxt-PlanetX/blob/ba4043bbc5d8b2fac8d54cf3769ebb36d6eda4d6/basic.ts
    #    specifically the ``lightSensor`` function definition for MakeCode. IMPORTANT: MakeCode ``pins.analogReadPin`` and micro:bit ``pin.read_analog()``
    #    return analog values in the range [0…1023]. This is different from CircuitPython ``AnalogIn.value``, which is [0…65535]!
    #  • MakeCode for the micro:bit implements a stepwise function, to convert the raw analog reading ``r`` in [0…1023] to illuminance in lux:
    #
    #                              ╭  r * 1600 / 200 = r * 8 = r << 3                                                      if r < 200
    #       brightness_in_lux(r) = ┥
    #                              ╰ 1600 + (r - 200) * (14000 - 1600) / (1023 - 200) = 1600 + (r - 200) * 12400 / 823     if r ≥ 200
    #
    # It is important to account for the different input domains on the MakeCode platform for the micro:bit with r in [0…1023], vs our
    # CircuitPython ``raw`` value in [0…65535]. To avoid numerical artifacts, we clamp ``raw`` to [0…65535] first. Then, we rescale ``raw`` to
    # the domain of [0…1023]: r = (raw * 1023) // 65535. Lastly, we apply the formula from ``brightness_in_lux``.
    if raw < 0:
        raw = 0
    elif raw > 65535:
        raw = 65535
    r = (raw * 1023) // 65535
    if r < 200:
        return r << 3
    return 1600 + (r - 200) * 12400 // 823


class PlanetXLightSensor:
    """One PlanetX light sensor on J1 or J2.

    Only interface ports J1 or J2 on the Nezha2 board are supported, because the light sensor sends a voltage for how
    bright it is. J1 and J2 are the yellow-marked ports, meaning they can read that voltage. J3 and J4 are red and only
    understand on or off (digital values). Passing J3 or J4 raises ``ValueError``.
    ```
        from planetx import Nezha2, PlanetXLightSensor

        light = PlanetXLightSensor(port=Nezha2.J1)
        print(light.lux())
    ```
    """

    def __init__(self, *, port: Port) -> None:
        if not isinstance(port, Port) or port.analog_pin is None:
            raise ValueError("The light sensor needs an analog port: J1 or J2.")
        assert analogio is not None, "analogio is CircuitPython-only; tests must replace light.analogio"
        port.claim_jack()
        try:
            self._adc = analogio.AnalogIn(port.analog_pin)
            self._port = port
        except Exception:
            port.release_jack()
            raise

    def lux(self) -> int:
        """Measurement of how bright it is, as a whole number in units of lux [unit symbol ``lx``].
        Scientifically called "illuminance".

        An illuminance of ``0 lx`` is as dark as this sensor measures, and that is dark to the human eye. ``100 lx`` is a
        dim corridor: just enough to walk, not a good light for reading. About ``500 lx`` is a classroom or office where you
        read and write. About ``14000 lx`` is the highest reading this sensor can return: full daylight out of the sun. Direct
        sun is much brighter, beyond what this sensor can measure, and the reading stays near ``14000 lx`` there.

        A reading near ``100 lx`` can wobble by a few tens of lux from one call to the next, so ``if light.lux() < 100`` can flip
        on and off from one call to the next. Use two limits:
        ```
            is_dark = False
            ...

            level = light.lux()
            if level < 80:
                is_dark = True
            elif level > 120:
                is_dark = False

            ...
            if is_dark:
                # switch light on
            else:
                # switch light off
        ```
        80 and 120 are an example gap around 100. Widen the gap if the reading still flickers. Between the two limits, ``is_dark``
        stays what it was. This could run in a loop. When you take several readings, wait between them:
        ``await asyncio.sleep_ms(0)`` or longer, so other tasks that are ready get a chance to run.

        Averaging is a second way to keep measurement noise down. ``lux()`` is one reading. ``average_lux`` reads several times,
        adds those readings, and converts to lux only once. It also waits between readings so the rest of the program keeps running.
        More readings take longer.
        """
        # One ``AnalogIn.value``, then one ``_to_lux``. This call does not yield.
        return _to_lux(self._adc.value)

    async def average_lux(self, measurements: int = 10, pause_ms: int = 0) -> int:
        """How bright it is, averaged, measured in lux (unit symbol ``lx``). Illuminance is the scientific term for "how bright it is".
        One reading can jump around, so this function averages ``measurements`` (default 10). One jumpy reading then impacts less.

        An illuminance of ``0 lx`` is as dark as this sensor measures, and that is dark to the human eye. ``100 lx`` is a dim corridor:
        just enough to walk, not a good light for reading. About ``500 lx`` is a classroom or office where you read and write.
        About ``14000 lx`` is the highest reading this sensor can return: full daylight out of the sun. Direct sun is much brighter,
        beyond what this sensor can measure, and the reading stays near ``14000 lx`` there.

        Between readings this waits ``pause_ms`` milliseconds, so other tasks that are ready get a chance to run. In comparison, the
        other function ``lux()`` does not wait and takes every reading before anything else runs. A ``pause_ms`` of 0 still gives those
        tasks one turn, then this continues. It does not wait until they have finished. A larger ``pause_ms``, or more ``measurements``,
        makes this call take longer.

        The following is a usage example. In general, you always have to expect some noise, despite averaging. For example,
        a reading near ``100 lx`` can wobble by a few tens of lux from one call to the next, so a check like ``if level < 100`` can
        flip-flop on and off. It is better to say that we consider it dark for sure below 100-10 lx and bright for sure above 100+10 lx.
        In between, it stays what it was, so it does not flip-flop quickly between dark and bright.
        The more measurements you average, the steadier the result, so you can choose tighter limits. The example below averages 70 readings.
        ```
            class DarknessWatcher:
                # Tracks whether it is dark. run() needs to be executed in the background, then query the state with is_dark().
                def __init__(self, light_sensor):
                    self._light = light_sensor
                    self._is_dark = False

                def is_dark(self) -> bool:
                    return self._is_dark

                async def run(self):
                    while True:
                        level = await self._light.average_lux(measurements=70)
                        if level < 90:
                            self._is_dark = True
                        elif level > 110:
                            self._is_dark = False
                        await asyncio.sleep_ms(100)

            watcher = DarknessWatcher(light_sensor)
            asyncio.create_task(watcher.run()) # schedules the task to run in the background but does not execute it
            await asyncio.sleep_ms(300) # give the task we just started some time to run and do its first light measurement
            dark = watcher.is_dark()
        ```
        ``run`` keeps ``_is_dark`` up to date. ``is_dark()`` is how other code reads it while ``run`` is waiting. ``sleep_ms(100)`` waits
        100 milliseconds between averages. 90 and 110 are 100 minus 10 and 100 plus 10, a tighter gap than one reading uses. Between those
        two limits, ``_is_dark`` stays what it was.
        """
        # One wait after each reading except the last. ``sleep_ms(0)`` is one yield.
        if type(measurements) is not int:
            raise TypeError(f"average_lux(): 'measurements' must be an integer, got '{measurements}'")
        if measurements < 1:
            raise ValueError(f"average_lux(): 'measurements' must be >= 1, got '{measurements}'")
        if type(pause_ms) is not int:
            raise TypeError(f"average_lux(): 'pause_ms' must be an integer, got '{pause_ms}'")
        if pause_ms < 0:
            raise ValueError(f"average_lux(): 'pause_ms' must be >= 0, got '{pause_ms}'")
        total = 0
        for index in range(measurements):
            total += self._adc.value
            if index + 1 < measurements:
                await asyncio.sleep_ms(pause_ms)
        return _to_lux(total // measurements)

    def deinit(self) -> None:
        """Release the analog pin. This lets you plug a different sensor into the same port. The program cannot
        see that the plug happened, so program a button press to signal the new sensor is plugged in and ready to
        use, and only then initialize the new sensor."""
        if self._adc is not None:
            try:
                self._adc.deinit()
            except Exception as error:
                _print_exception(error)
            self._adc = None
        if self._port is not None:
            self._port.release_jack()
            self._port = None
