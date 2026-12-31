# How MakeCode (micro:bit) turns a number into text

Checked 2026-12-29 by reading the MakeCode sources. Status: **evidence-supported** (source reading; nothing was run on a micro:bit). Purpose: a student who
comes from MakeCode expects `0.27` when a block shows a speed, so this library prints plain hundredths too (`laps_per_sec` in `lib/planetx/motor.py`; hardware
note `Notes/hardware/EF05071_smart-brick-motor.md`, C31). This note records what MakeCode does, with references to check and to read further.

## Answers

| Question | Answer |
|---|---|
| What does the block `show number` do with a non-integer? | It rounds to 2 decimals, then prints: `0.27` shows `0.27`, `0.0015` shows `0.002`, `1/3` shows `0.33`, `0.999` shows `1`. It adds decimals only while the rounded value would be 0, so `1e-7` shows `1e-7`. |
| How does `convertToText(x)`, `x.toString()` or `serial.writeNumber(x)` print a number? | At most 15 significant digits, trailing zeros dropped. A value below 1 gets 14 significant digits, because the code takes `(int)log10(d)`, which truncates toward zero. `0.1 + 0.2` prints `0.3`, `1/3` prints `0.33333333333333`. |
| Is scientific notation used? | Yes, for values below `1e-6` or above `1e21` (examples `1e-7`, `1.5e+21`); below `1e-6` the mantissa is not normalized (`1.5e-7` prints `0.15e-6`). The speed values of this library (0.01 to about 182) never get there. |
| Which number type does the micro:bit use? | A 64-bit `double`, except that integers from -2^30 to 2^30 - 1 are stored tagged. A product such as `27 * 0.01` is an ordinary double multiplication. The 15-digit output hides its rounding noise, so it prints `0.27`. |

So the MakeCode block `speed (laps/sec)` of the ElecFreaks package (`Math.floor(retData / 3.6) * 0.01`, see `laps_per_sec`) shows clean hundredths, and so does this
library, which divides by 100 instead of multiplying by 0.01 (on the BPI-Bit-S2 the multiplication prints extra digits for some values, C31).

## The path from a block to the text

1. `basic.showNumber(value)`: `if (isNaN(value)) showString("?") else showString(Math.roundWithPrecision(value, 2).toString(), interval)`.
2. `convertToText(value)` is `"" + value`; `serial.writeNumber(value)` calls `writeString(value.toString())`.
3. `Number.toString()` is declared with `shim=numops::toString`. The C++ function `numops::toString` returns `itoa` for a tagged integer and calls `mycvt` for a double.
4. `mycvt(d, buf)` scales `d` to an integer of `DIGITS = 15` digits (`dd = (uint64_t)(d * 10^(DIGITS - pw - 1) + 0.5)`), prints it with the dot in place and drops
   trailing zeros; outside `1e-6` to `1e21` it normalizes and appends `e`, then the exponent.

## References

Permalinks name the commit read on 2026-12-29. "Re-read" means the lines were read again in the file at that commit; the others are as reported by a first research pass.

| What | Where | Re-read |
|---|---|---|
| `showNumber` (rounds to 2 decimals) | https://github.com/microsoft/pxt-microbit/blob/1e04a22743fb5e482cc47cc121781e7d3b6d994b/libs/core/basic.ts#L13-L18 | yes |
| `convertToText` is `"" + value` | https://github.com/microsoft/pxt-microbit/blob/1e04a22743fb5e482cc47cc121781e7d3b6d994b/libs/core/control.ts#L206-L208 | yes |
| `serial.writeNumber` | https://github.com/microsoft/pxt-microbit/blob/1e04a22743fb5e482cc47cc121781e7d3b6d994b/libs/core/serial.ts#L83-L85 | no |
| `roundWithPrecision` | https://github.com/microsoft/pxt/blob/a124ae650d9a0e3ef8ec0fc8237ed8b1883f33e3/libs/pxt-common/pxt-helpers.ts#L575-L593 | yes |
| `Number.toString` is `shim=numops::toString` | https://github.com/microsoft/pxt/blob/a124ae650d9a0e3ef8ec0fc8237ed8b1883f33e3/libs/pxt-common/pxt-core.d.ts#L516-L522 | no |
| `numops::toString` | https://github.com/microsoft/pxt-common-packages/blob/f5af667c23fdee5609b69d9b0a9c71b64d6b1af1/libs/base/core.cpp#L1282-L1333 | lines 1282-1300 |
| `mycvt`: `DIGITS` L1151, `pw` L1174, e-notation range L1177-1178, scaling L1194-1200 | https://github.com/microsoft/pxt-common-packages/blob/f5af667c23fdee5609b69d9b0a9c71b64d6b1af1/libs/base/core.cpp#L1148-L1243 | yes |
| `muls` and `NUMOP` (double multiplication) | https://github.com/microsoft/pxt-common-packages/blob/f5af667c23fdee5609b69d9b0a9c71b64d6b1af1/libs/base/core.cpp#L1005-L1022 and `#L947` | yes |
| `NUMBER` is `double` unless `PXT_USE_FLOAT` | https://github.com/microsoft/pxt-common-packages/blob/f5af667c23fdee5609b69d9b0a9c71b64d6b1af1/libs/base/pxtbase.h#L41-L45 | yes |
| `PXT_USE_FLOAT` is set only by the compile switch `numFloat` | `pxtlib/shared/extensioninfo.ts` in https://github.com/microsoft/pxt (default branch on 2026-12-29) | yes |
| The micro:bit target declares `"floatingPoint": true` and `"taggedInts": true` | `pxtarget.json` in https://github.com/microsoft/pxt-microbit (default branch, about line 81) | yes |

To read a file at a commit without a browser: `gh api -H "Accept: application/vnd.github.raw" "repos/microsoft/pxt-common-packages/contents/libs/base/core.cpp?ref=f5af667c23fdee5609b69d9b0a9c71b64d6b1af1"`.

## Worked values

Computed by a Python transcription of `mycvt` and of the `roundWithPrecision` loop (a first research pass; not re-run when this note was written, and not device output):

| Input | `toString` / `convertToText` | `showNumber` |
|---|---|---|
| `0.27`, `0.99` | `0.27`, `0.99` | `0.27`, `0.99` |
| `0.1 + 0.2` | `0.3` | `0.3` |
| `1/3` | `0.33333333333333` | `0.33` |
| `123456789.123456789` | `123456789.123457` | not computed |
| `1e-6`, `9.9e-7`, `1e-7` | `0.000001`, `0.99e-6`, `1e-7` | not computed, not computed, `1e-7` |
| `1e21`, `1.5e21` | `1000000000000000000000`, `1.5e+21` | not computed |
| `0.0015`, `0.999` | not computed | `0.002`, `1` |

## Not verified

- That the micro:bit build leaves `PXT_USE_FLOAT` unset. A search of `pxt-microbit` for `numFloat` and `PXT_USE_FLOAT` found nothing (a second search hit GitHub's rate limit), and the declared `floatingPoint` / `taggedInts` fit doubles with tagged integers.
- The browser simulator. Its conversion is probably JavaScript's own (`0.1 + 0.2` would show `0.30000000000000004` there); the pxsim implementation was not read.
- Behaviour on a device (libm `log10` and `floor`, the compiled encoding of the literal `0.01`).
- Which version of `pxt-common-packages` a given micro:bit editor release pins.
