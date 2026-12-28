# studio

The animated images in the profile README are SVGs written by Python. They move with CSS alone.

- `stats.py` reads the numbers from the GitHub API
- `panel.py` draws the live dial
- `hero.py` draws the globe, `cards.py` the project scenes
- `stack.py` draws the tools panel; the marks in `icons.json` come from Simple Icons (CC0) and Devicon (MIT) and belong to their owners
- `kit.py` holds the type, colours and geometry they share

The [workflow](../.github/workflows/stats.yml) redraws the dial every hour and pushes it to the `live` branch, which only holds the latest version.

Fonts: Schibsted Grotesk and Noto Sans Old Turkic, both under the SIL Open Font License.
