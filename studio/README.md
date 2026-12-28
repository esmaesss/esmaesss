# studio

The profile is one page of three.js scenes in [`docs/`](../docs). GitHub can't run it inside a README, so the README shows short films of the same scenes.

- `stats.py` reads the numbers from the GitHub API
- `capture.py` films the scenes into looping images

The [workflow](../.github/workflows/stats.yml) films the dial again every three hours and pushes it to the `live` branch with the data the page reads.
