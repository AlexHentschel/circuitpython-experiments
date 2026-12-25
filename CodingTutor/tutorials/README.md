# Tutorials

Holds the Tutor's tutorials: one subfolder per tutorial. Everything in this folder except this `README.md` is ignored by git
(the repository's `.gitignore`), so tutorials stay private by default: a tutorial may contain figures or text that are fine for
personal use but must not be published. Updating the Tutor's checkout leaves the tutorials in place.

## Adding a tutorial

1. Create a subfolder with a short, lowercase name, for example `exp16-onboarding/`.
2. Put a `manifest.md` in it (below), the tutorial's material (experiments, given programs, handouts, figures) and the
   expected answers. Expected answers live here, never in the Tutor core or in a student's records.
3. The Tutor lists the subfolders that have a `manifest.md` and reads the one in use.

## What a manifest holds

- **Name** and a one-line description of what the tutorial teaches.
- **Hardware:** board, controller, modules and the ports they use.
- **Prerequisites:** what the student should have done before (another tutorial's experiments, or none).
- **Settings:** for example the recommended CircuitPython version that the tutorial's libraries were tested on.
- **Contents:** the experiments or sections in order, each with its file.
- **Solution material:** the files that hold solutions or expected answers; the Tutor never quotes them as hints.

Publishing a tutorial is an explicit choice: add a `!` exception for its subfolder to `.gitignore`, after checking that every
file in it may be published.
