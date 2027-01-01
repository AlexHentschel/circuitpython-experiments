# Suggested Software stack

written: Dec 2026 for MacOS 27.3

# Git
* github command line client: Apple ships a binary package of Git with Xcode Command Line Tools. You can install this via:
  ```
  $ xcode-select --install
  ```
  Note: this updates only with the `xcode` tools, which is not the most frequent but find for casual coding projects
* SourceTree (by Atlassian) as GUI for managing Git version control repositories : https://www.sourcetreeapp.com/ (this comes as a zip: unpack and dragg into `Applications` folder in `Finder` on MacOS)

# Python
* miniconda: https://www.anaconda.com/docs/getting-started/installation
  Why: Miniconda is used only as a small stand-alone Python interpreter that stays fixed, outside the tools macOS manages, so the Python version is pinned and never updates by itself.
  Recommended install location: `~/Development/Python/PythonDistros/<name>`, for example `~/Development/Python/PythonDistros/Miniconda_python3.14_26.10.0`
  (with the shell installer: `bash <installer>.sh -p <that folder>`).
* then create circuit-python specific Virtual environment in `~/Development/Python/PythonVEs`, named `CircuitPython_<python version>_VsCode`
  (adjust the Miniconda folder name and the version to your install; Python 3.10 or newer, 3.12 or newer recommended):
  ```
  $ mkdir -p ~/Development/Python/PythonVEs
  $ ~/Development/Python/PythonDistros/Miniconda_python3.14_26.10.0/bin/python -m venv --symlinks ~/Development/Python/PythonVEs/CircuitPython_3.14_VsCode
  $ source ~/Development/Python/PythonVEs/CircuitPython_3.14_VsCode/bin/activate
  $ python -m pip install -r python-packages/ve-core_default.txt
  $ python -m pip install --no-deps -r python-packages/ve-core_default_no-deps.txt
  ```
  (the two lists (`….txt`) are in the `python-packages` folder next to this file; run the last two commands from this file's folder. What they
  install and why: `PYTHON-ENVIRONMENTS_OVERVIEW.md`.)
  Activate the environment in every new terminal, check it, and leave it again:
  ```
  $ source ~/Development/Python/PythonVEs/CircuitPython_3.14_VsCode/bin/activate
  $ which python
  $ python --version
  $ deactivate
  ```
  (`which python` shows a path inside `CircuitPython_3.14_VsCode` while the environment is active.)
  If `pip` is missing ("No module named pip"): `python -m ensurepip --upgrade`.
  
  
  * In VS Code: Command Palette (`Cmd+Shift+P`) > "Python: Select Interpreter" > `~/Development/Python/PythonVEs/CircuitPython_3.14_VsCode/bin/python`.



# VSCode

[VSCode IDE](https://code.visualstudio.com/) (by Microsoft)

## VS Code Extensions:

* **Claude Code for VS Code** [Visual Studio Marketplace](https://marketplace.visualstudio.com/items?itemName=anthropic.claude-code)
* **Claude Diff & Edit** by Daniel Farkash: [Visual Studio Marketplace](https://marketplace.visualstudio.com/items?itemName=dfarkash.claude-edits-scm), [github](https://github.com/Danielfarkashh/claude-edits-scm)
* **Code Spell Checker** by Street Side Software: [Visual Studio Marketplace](https://marketplace.visualstudio.com/items?itemName=streetsidesoftware.code-spell-checker)
* **indent-rainbow** by oderwat: [Visual Studio Marketplace](https://marketplace.visualstudio.com/items?itemName=oderwat.indent-rainbow), [github](https://github.com/oderwat/vscode-indent-rainbow)

* **Pylance** by Microsoft: [Visual Studio Marketplace](https://marketplace.visualstudio.com/items?itemName=ms-python.vscode-pylance)
* **Ruff** by Astral Software: [Visual Studio Marketplace](https://marketplace.visualstudio.com/items?itemName=charliermarsh.ruff)

## Light color scheme (optional)

VS Code follows the macOS appearance by default. To always use the light theme:

* Command Palette (`Cmd+Shift+P`) > "Preferences: Color Theme" > **Default Light Modern**.
* If the theme still flips to dark with the system appearance: Settings (`Cmd+,`) > search "Auto Detect Color Scheme" > untick `Window: Auto Detect Color Scheme`.

The same in `settings.json` (Command Palette > "Preferences: Open User Settings (JSON)"):

```json
"workbench.colorTheme": "Default Light Modern",
"window.autoDetectColorScheme": false,
```



---

# Misc (leave for now, to be cleaed or copy-pasted later)



[Visual Studio Marketplace](), [github]()
[Visual Studio Marketplace](), [github]()
[Visual Studio Marketplace](), [github]()
[Visual Studio Marketplace](), [github]()


