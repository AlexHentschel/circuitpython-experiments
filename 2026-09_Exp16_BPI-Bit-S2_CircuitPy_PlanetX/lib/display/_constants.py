"""
Dimensions and encoding limits shared across the ``display`` package.

Pure module: no hardware imports (``board``, ``neopixel``, ``rainbowio``).
Hardware-coupled values (``PIXEL_PIN``, ``BRIGHTNESS``) live in ``core.py``
so host-side tests can import the rest of the package without a device.

Distinctions preserved here:
  * ``WIDTH`` / ``HEIGHT`` -- current display geometry (parametric).
  * ``_MAX_HEIGHT_PER_COLUMN_BYTE`` -- hard encoding limit (8 bits per byte)
    of the column-major bitmap format. Independent of display geometry;
    exceeding it is a storage-format redesign, not a resize.
"""

# ---------------------------------------------------------------------------
# Display geometry
# ---------------------------------------------------------------------------
WIDTH = 5
HEIGHT = 5
NUM_PIXELS = WIDTH * HEIGHT

# Encoding-imposed hard limit: each column is stored as a single byte, so at
# most 8 rows can be encoded. This is a property of the column-major byte
# format, NOT of the display geometry. Error messages must distinguish the
# two: exceeding this is a storage-format redesign, not a simple resize.
_MAX_HEIGHT_PER_COLUMN_BYTE = 8
