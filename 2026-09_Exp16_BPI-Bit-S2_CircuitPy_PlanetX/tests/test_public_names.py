"""
Overnight public-name and hardware-hook checks without importing ``board`` or ``core``.
"""

import ast
import pathlib

import pytest

from display._constants import WIDTH, HEIGHT, NUM_PIXELS


ROOT = pathlib.Path(__file__).resolve().parent.parent
CORE = ROOT / "lib" / "display" / "core.py"
BUTTONS = ROOT / "lib" / "buttons.py"
PLANETX_BUTTON = ROOT / "lib" / "planetx" / "button.py"


def _module_ast(path):
    return ast.parse(path.read_text())


def _class_names(tree):
    return {n.name for n in tree.body if isinstance(n, ast.ClassDef)}


def _class_methods(tree, class_name):
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == class_name:
            return {
                n.name
                for n in node.body
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
            }
    raise AssertionError(f"class {class_name} not found")


def _assign_literal(tree, name):
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id == name:
                    return ast.literal_eval(node.value)
    raise AssertionError(f"assignment {name} not found")


def test_geometry_is_5x5():
    """Display constants are a 5×5 grid (25 pixels).

    - Covers: leftover Exp14 8×8 WIDTH/HEIGHT after the overnight swap.
    - How: ``WIDTH == HEIGHT == 5`` and ``NUM_PIXELS == 25``.
    """
    assert WIDTH == HEIGHT == 5
    assert NUM_PIXELS == 25


def test_display_student_ops_exist_on_display_class():
    """``Display`` still has the LightTower operation names.

    - Covers: rename/drop of ``show_string`` / ``show_icon`` / … during the 5×5 fork.
    - How: AST of ``core.py`` (no import); membership of the name list.
    """
    methods = _class_methods(_module_ast(CORE), "Display")
    for name in ("show_string", "hold", "show_icon", "show_number", "show_arrow", "clear"):
        assert name in methods, name


def test_button_student_ops_exist():
    """Board buttons expose letter properties, ``on_pressed``, ``on_released``, and ``run``.

    - Covers: leftover ``PushButtonBase`` / ``_SwitchLane`` / ``clear``, or a missing ``run``.
    - How: AST of ``buttons.py``; class names and methods.
    """
    tree = _module_ast(BUTTONS)
    names = _class_names(tree)
    assert "Buttons" not in names
    assert "PlanetXButtonSensor" not in names
    assert "PushButtonBase" not in names
    assert "_SwitchLane" not in names
    assert "_ButtonPair" not in names
    assert {"Button", "OnboardButtons"} <= names

    button = _class_methods(tree, "Button")
    for name in ("deinit", "run"):
        assert name in button, name
    for name in ("clear", "clear_pressed", "clear_released", "update"):
        assert name not in button, name

    switch = _class_methods(tree, "_Switch")
    for name in ("on_pressed", "on_released", "_run", "_deinit"):
        assert name in switch, name
    for name in ("deinit", "run"):
        assert name not in switch, name

    ab = _class_methods(tree, "OnboardButtons")
    for name in ("button_a", "button_b", "run", "deinit"):
        assert name in ab, name
    for name in ("clear", "clear_pressed", "clear_released", "update"):
        assert name not in ab, name


def test_planetx_button_student_ops_exist():
    """``PlanetXButtonSensor`` lives in ``planetx`` with C/D button objects and ``run``.

    - Covers: class left in ``buttons.py``, a missing letter, or a leftover ``clear``.
    - How: AST of ``planetx/button.py``; required properties; ``clear`` and ``update`` absent.
    """
    tree = _module_ast(PLANETX_BUTTON)
    names = _class_names(tree)
    assert "PlanetXButtonSensor" in names
    px = _class_methods(tree, "PlanetXButtonSensor")
    for name in ("button_c", "button_d", "run", "deinit"):
        assert name in px, name
    for name in ("clear", "clear_pressed", "clear_released", "update"):
        assert name not in px, name


def test_brightness_cap_in_core_source():
    """``BRIGHTNESS`` in ``core.py`` is 0.20 (Exp09 used 0.1).

    - Covers: leftover 0.1 / 1.0 after the copy.
    - How: AST literal of the module-level assignment; ``pytest.approx(0.20)``.
    """
    assert _assign_literal(_module_ast(CORE), "BRIGHTNESS") == pytest.approx(0.20)


def test_pixel_pin_is_neopixel_in_core_source():
    """``PIXEL_PIN`` is ``board.NEOPIXEL``, not a GPIO number.

    - Covers: leftover Exp14 pin (e.g. GP0) after the BPI-Bit-S2 copy.
    - How: AST of the assignment; attribute name ``NEOPIXEL``. Does not import ``board``.
    """
    tree = _module_ast(CORE)
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id == "PIXEL_PIN":
                    assert isinstance(node.value, ast.Attribute)
                    assert node.value.attr == "NEOPIXEL"
                    return
    raise AssertionError("PIXEL_PIN not found")


def test_font_path_is_makecode_5_not_freemono():
    """``core.py`` points at ``font_makecode_5``, not Exp14 ``font_free_mono_8``.

    - Covers: leftover PCF path after the DAL table swap.
    - How: substring search of ``core.py`` source (no import).
    """
    src = CORE.read_text()
    assert "font_makecode_5" in src
    assert "font_free_mono_8" not in src


def test_fused_scan_is_wired_in_render_pattern():
    """``Display.render_pattern`` calls ``self._write_pattern_on_the_fly`` (not only defines it).

    - Covers: helper present in the class but unused (Exp14 sketch state).
    - How: AST walk of ``render_pattern``; an ``Attribute`` call ``self._write_pattern_on_the_fly``.
    """
    src = CORE.read_text()
    assert "_write_pattern_on_the_fly" in src
    # render_pattern body must call the fused helper (not only define it).
    tree = _module_ast(CORE)
    display_methods = [
        n for n in tree.body
        if isinstance(n, ast.ClassDef) and n.name == "Display"
    ][0]
    render = [
        n for n in display_methods.body
        if isinstance(n, ast.FunctionDef) and n.name == "render_pattern"
    ][0]
    calls = [
        n.func.attr for n in ast.walk(render)
        if isinstance(n, ast.Call)
        and isinstance(n.func, ast.Attribute)
        and isinstance(n.func.value, ast.Name)
        and n.func.value.id == "self"
    ]
    assert "_write_pattern_on_the_fly" in calls


def test_default_text_path_has_no_column_buffer():
    """``render_string`` does not build a ``bytearray``, and ``_center_window`` is gone.

    - Covers: the centered window buffer coming back on the default text path.
    - How: AST of ``core.py``. No module-level ``_center_window``. ``render_string`` has no ``bytearray`` name.
    """
    tree = _module_ast(CORE)
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == "_center_window":
            raise AssertionError("_center_window is still defined")
    render = _display_method("render_string")
    for inner in ast.walk(render):
        if isinstance(inner, ast.Name) and inner.id == "bytearray":
            raise AssertionError("render_string references bytearray")


def _display_method(name):
    tree = _module_ast(CORE)
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == "Display":
            for method in node.body:
                if isinstance(method, (ast.FunctionDef, ast.AsyncFunctionDef)) and method.name == name:
                    return method
    raise AssertionError(f"Display.{name} not found")


def test_render_string_and_render_number_are_sync_defs():
    """``render_string`` and ``render_number`` are plain functions. The timed shows stay async.

    - Covers: the static text calls being ``async def``, or ``show_string`` / ``show_number`` becoming sync.
    - How: AST of ``Display`` in ``core.py``; ``FunctionDef`` versus ``AsyncFunctionDef``.
    """
    for name in ("render_string", "render_number", "render_image"):
        assert type(_display_method(name)) is ast.FunctionDef, name
    for name in ("show_string", "show_number", "scroll_string", "scroll_number", "scroll_image"):
        assert type(_display_method(name)) is ast.AsyncFunctionDef, name


def test_verb_grid_names_and_keyword_only_times():
    """The M2 names exist, ``step`` and ``Image._scroll_image`` are gone, and times are by name.

    - Covers: ``scroll_image`` still taking ``step``, or ``duration_ms`` / ``interval_ms`` becoming positional.
    - How: AST of ``Display`` and ``Image`` in ``core.py``.
    """
    methods = _class_methods(_module_ast(CORE), "Display")
    for name in ("render_image", "scroll_string", "scroll_number", "scroll_image", "show_string", "show_number"):
        assert name in methods, name
    image_methods = _class_methods(_module_ast(CORE), "Image")
    assert "_scroll_image" not in image_methods
    for name in ("scroll_string", "scroll_number", "scroll_image"):
        method = _display_method(name)
        assert [arg.arg for arg in method.args.kwonlyargs] == ["interval_ms", "loop", "blank_edges"], name
        assert "step" not in [arg.arg for arg in method.args.args], name
    for name in ("show_string", "show_number", "show_pattern", "show_icon", "show_arrow", "show_image", "show_filled"):
        method = _display_method(name)
        assert "duration_ms" in [arg.arg for arg in method.args.kwonlyargs], name


def _leds_color_names():
    import leds

    return sorted(n for n in vars(leds) if n.isupper() and isinstance(getattr(leds, n), tuple))


def test_display_package_does_not_re_export_colors():
    """Colors have one home, ``leds``. ``display`` has no ``RED``, ``WHITE``, ``OFF`` and so on.

    - Covers: a student seeing two names for one color (``display.RED`` and ``leds.RED``), or a color constant slipping back into ``display``.
    - How: every upper-case tuple in ``leds`` (the colors and ``RAINBOW``) is absent from the ``display`` package namespace.
    """
    import display

    names = _leds_color_names()
    assert "RED" in names and "OFF" in names and "RAINBOW" in names
    assert [n for n in names if hasattr(display, n)] == []


def test_example_programs_get_colors_from_leds_only():
    """The ``code*.py`` programs write ``leds.<COLOR>`` for a color, with ``import leds``, and never ``display.<COLOR>``.

    - Covers: an example that still uses a removed ``display.RED``, a misspelled ``leds.`` name, or ``leds`` used without being imported.
    - How: AST walk of each ``code*.py``. Every ``leds.X`` names an attribute that exists in ``leds``. No ``display.X`` is a color name.
      A program that uses ``leds`` has an ``import leds`` statement.
    """
    import leds

    colors = set(_leds_color_names())
    for path in sorted(ROOT.glob("code*.py")):
        tree = ast.parse(path.read_text())
        imports_leds = any(isinstance(n, ast.Import) and any(a.name == "leds" for a in n.names) for n in ast.walk(tree))
        uses_leds = False
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
                if node.value.id == "leds":
                    uses_leds = True
                    assert hasattr(leds, node.attr), f"{path.name}:{node.lineno}: leds.{node.attr} does not exist"
                if node.value.id == "display":
                    assert node.attr not in colors, f"{path.name}:{node.lineno}: display.{node.attr} is a color; use leds.{node.attr}"
        assert imports_leds or not uses_leds, f"{path.name} uses leds without importing it"


def test_display_package_exports_onboard_led_matrix_and_not_the_old_instance():
    """The board-only import group of ``display/__init__.py`` exports ``OnboardLedMatrix`` and no module-level ``display`` instance.

    - Covers: the constructor-shaped accessor missing from the package, or ``display.display`` still exported next to it.
    - How: the names imported from ``.core`` in ``lib/display/__init__.py`` are read from its AST (the import itself needs a board).
    """
    tree = ast.parse((ROOT / "lib" / "display" / "__init__.py").read_text())
    names = {a.name for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module == "core" for a in n.names}
    assert "OnboardLedMatrix" in names
    assert "display" not in names


def _old_spelling_lines(path):
    """Lines of ``path`` that write the old ``display.display`` instance access."""
    return [i for i, line in enumerate(path.read_text().splitlines(), 1) if "display.display" in line]


def test_no_program_library_or_readme_uses_the_old_display_display_spelling():
    """Programs, library modules and the display README reach the matrix through ``display.OnboardLedMatrix()``, never ``display.display``.

    - Covers: a stale example or program that fails on the board with ``AttributeError`` after the instance was replaced by the accessor.
    - How: every ``code*.py``, ``lib/**/*.py`` and ``lib/display/README.md`` is scanned for the text ``display.display``.
    """
    paths = sorted(ROOT.glob("code*.py")) + sorted((ROOT / "lib").rglob("*.py")) + [ROOT / "lib" / "display" / "README.md"]
    found = {p.relative_to(ROOT).as_posix(): _old_spelling_lines(p) for p in paths}
    assert {k: v for k, v in found.items() if v} == {}
