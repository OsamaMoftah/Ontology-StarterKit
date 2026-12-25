# Agent comparison

Does this kit make an agent's answers more accurate than the plain CSV files? On these two small tables, no. The [page on the site](../../docs/questions/does-an-ontology-make-agents-more-accurate.md) explains the result and its limits.

| Set-up | Files | Right |
| --- | --- | --- |
| `table`: the CSV files | `data/*.csv` | 99 of 100 |
| `described`: the CSV files and a note on each column | `data/*.csv`, `data/columns.md` | 100 of 100 |
| `kit`: this kit | `packs/`, asked through `kit.py` | 99 of 100 |

- `questions.json`: 20 questions with the answers, committed before the first run. `null` means the data can't answer it.
- `prompt.md`: what every agent was told. Each agent saw the questions without the answers.
- `packs/`: made with `ontokit init`, plus two questions per pack written by hand.
- `results/`: the 15 recorded answer files, unedited.
- `score.py`: marks them. Run `python evals/agent-comparison/score.py`.

The agents were Claude Haiku, run on 25 December 2026 as separate agents with no shared memory. `kit.py` calls the same functions as the MCP server, because the agents couldn't load a server of their own.

`kit-3` was run twice. The first attempt stopped before answering, because it looked for the questions in the wrong folder.
