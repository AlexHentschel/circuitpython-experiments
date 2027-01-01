# Python environment on a student's laptop: note for the auditor

Besides VS Code, the student's laptop needs one **Python virtual environment**: a folder that holds the small tools the CircuitPython
work uses on the computer (e.g. serial console, library installer). It is named
`CircuitPython_<python version>_VsCode`, for example `CircuitPython_3.14_VsCode` (the Python environment on the developer machine for developing projects in CircuitPython),
and is made from the stand-alone Miniconda interpreter, which stays fixed on purpose, in the steps of `vs-code_setup.md`.

After creating it, install the default packages (about 28 MB; run from this folder; no activation needed):

```
~/Development/Python/PythonVEs/CircuitPython_3.14_VsCode/bin/python -m pip install -r python-packages/ve-core_default.txt
~/Development/Python/PythonVEs/CircuitPython_3.14_VsCode/bin/python -m pip install --no-deps -r python-packages/ve-core_default_no-deps.txt
```

That is all a beta tester needs at the start; the Tutor offers anything else later and installs it only after the student's yes. The
files in `python-packages/` and `PYTHON-ENVIRONMENTS_OVERVIEW.md` are written for an AI, not for you: let an AI read them if you want
details or want to change the lists (the decisions and what is still open are in § 6 of the overview).
