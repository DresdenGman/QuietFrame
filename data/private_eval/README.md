# Private recorded-video eval

This directory is the local drop zone for a short clip and its labels. Git ignores everything here except this note and `.gitkeep`.

Do not commit recordings, stills, or `labels.json`. CI does not read this directory. `python -m quietframe.eval.recorded` skips when `labels.json` is absent.

The consent checklist, the redaction checklist, the schema, and the command are in [the recorded-video eval note](../../docs/RECORDED_EVAL.md).

A clip in this folder is not a street test and not a certified-aid result.
