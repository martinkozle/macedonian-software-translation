# The website

A page that shows what the repository has and checks a translation file in the browser. There is no server: the page runs the skill's own Python checker in [Pyodide](https://pyodide.org), so the page, `check.py` and an agent with the skill give the same findings.

You need Node 24 and Python 3.

```sh
npm ci
npm run build                      # writes dist/
npm run serve                      # http://localhost:4173/macedonian-software-translation/
npm run format                     # Biome: format and lint
npm run types                      # TypeScript
npm run texts                      # checks our own Macedonian texts
npx playwright install chromium    # once
npm test                           # tests of dist/, so build first
```

| Where       | What                                                                                                                    |
| ----------- | ----------------------------------------------------------------------------------------------------------------------- |
| `text/`     | All texts of the page. Change both files together                                                                       |
| `example/`  | The two files of the example. The build checks them and puts the result in the page                                     |
| `bridge.py` | The only Python here: calls the checker and gives the result as JSON                                                    |
| `src/`      | The scripts and the style. `main.ts` connects the page, `worker.ts` runs Python, `report.ts` makes the HTML of a result |
| `build/`    | `build.ts` writes `dist/`, `page.ts` is the HTML of the page, `serve.ts` serves it locally                              |
| `tests/`    | Playwright tests, with the real checker                                                                                 |

The files of the skill are copied from `skills/` at each build. `.github/workflows/pages.yml` builds, tests and publishes the page from `main`. All links to our own files are relative, so the page works at any address.
