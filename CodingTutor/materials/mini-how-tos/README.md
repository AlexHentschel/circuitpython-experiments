# Mini how-tos (raw material for the Tutor's tooling help)

Short how-to notes on setting up a development machine on macOS: Python virtual environments, pip, Jupyter, Matplotlib backends,
PyCharm, pyenv, Poetry, Homebrew, SSH keys, and a list of common numerics packages (`standard_numerics_requirements.txt`). They are input for the Tutor's
help with tooling (direct help under the tutoring contract), not material to hand to a student as is. They show the minimal extent
of documentation worth keeping and good practice. Tools change, so the Tutor checks each step against current sources on the
internet and makes the final call.

Read them with these caveats:

- **Shell.** The commands are for `zsh`, the macOS default (`~/.zshrc`); the auditor recommends teaching `zsh`, and the student's
  own preference decides.
- **Python environments.** The auditor recommends Anaconda Python, with one virtual environment per purpose in a dedicated
  folder (for example `~/Development/PythonVEs/CircuitPython_3.13_VsCode`), which the Tutor can use as well. Miniconda is chosen as a fixed, portable, stand-alone interpreter outside the system-managed tools, so Python versions stay
  pinned and are not updated automatically (updates are a frequent source of breakage); the environments are plain `python -m venv` ones (`../../tutor-build/DESIGN-INPUTS.md`, DI-33).
- **Installing.** The Tutor installs nothing on a student's computer unless the student explicitly asks for it
  (`../../tutor-build/DESIGN-INPUTS.md`, DI-17).
