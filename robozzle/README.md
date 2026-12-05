# RoboZZle

A JavaScript remake of [RoboZZle](http://www.robozzle.com/), the programming puzzle by Igor Ostrovsky.

- `index.html` — what this is about
- `play.html` — the game: 12 starter levels, a level editor, and a library of 9,921 player-made levels
- `levels.json` — the level database (loaded by the library)
- `tools/` — scripts that built the starter levels and the database (see `tools/README.md`)

No build step: serve the folder (e.g. GitHub Pages) and open `index.html`.
`play.html` loads `levels.json` with `fetch`, so it needs to be served over HTTP, not opened as a local file.

Level data comes from players of robozzle.com via the
[RoboZZle level archive](https://github.com/lostmsu/RoboZZle.LevelArchive) and
[arnfaldur/RobozzleSolver](https://github.com/arnfaldur/RobozzleSolver); write-ups, videos and hints link to their original sources.
