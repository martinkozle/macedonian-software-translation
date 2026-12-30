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

| Where         | What                                                                                                                      |
| ------------- | ------------------------------------------------------------------------------------------------------------------------- |
| `text/`       | All texts of the page. Change both files together                                                                         |
| `example/`    | The example in the picture: English, Macedonian with mistakes and corrected. The build checks both                        |
| `bridge.py`   | The only Python here: calls the checker and gives the result as JSON                                                      |
| `src/`        | The scripts. `main.ts` connects the parts, `worker.ts` runs Python, `result-page.ts` makes the HTML of a result           |
| `src/styles/` | The style, one file for each part of the page. The colours and fonts are in `base.css`                                    |
| `build/`      | `build.ts` writes `dist/`, `page.ts` is the HTML of the page, `picture.ts` is the app in it, `serve.ts` serves it locally |
| `tests/`      | Playwright tests, with the real checker                                                                                   |

The build reads the marks and messages in the picture from the checker, the terms from `terms.tsv` (the search on the page loads all of them from `assets/glossary.json`), and the common mistakes from the table in `GUIDE.md`. It stops if the picture needs a finding that the checker does not give, or if the checker finds something in the corrected example.

The security policy of the page allows only our own files, so there are no `style` attributes in the HTML. Text from a file goes into the page only through the `html` tag in `src/html.ts`, which escapes it.

The files of the skill are copied from `skills/` at each build. `.github/workflows/pages.yml` builds, tests and publishes the page from `main`. All links to our own files are relative, so the page works at any address.
