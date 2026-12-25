# Do AI agents need an ontology?

Often not. An agent that reads one clean, well-named table, or answers from documents, can do without one. An ontology starts to help when the agent must be consistent about meaning: several sources, words that mean different things to different teams, or answers that someone will act on.

## What it changes

| Without one | With a small, tested one |
| --- | --- |
| The agent guesses what `owner` means from the column name | The model says that an owner is a team, and which things can have one |
| It writes a new query each time | It picks from questions with fixed queries |
| An empty cell may turn into a confident answer | "Not in the data" is a normal result |
| You notice a change in meaning when an answer is wrong | A test fails first |

It does not stop a model from misreading a result, choosing the wrong question or ignoring an answer. It gives the agent fewer ways to go wrong, and gives you something to check.

## When something simpler is enough

- **One table, one team:** good column names and a short description.
- **Finding text in documents:** ordinary search or retrieval.
- **Agreeing on words only:** a glossary.
- **Exact numbers from a warehouse:** a tested set of SQL queries or a metrics layer.

## Try it before you decide

Take ten rows of your own data and one question an agent gets wrong today.

```bash
ontokit init catalog --csv services.csv --class Service --link owner=Team
ontokit test catalog
```

Ask your agent the question with and without the pack, several times each, and compare the answers. If nothing improves, you have your answer. This project has not measured the effect for you, and one good demo does not prove it.

Next: [use your own data](../learn/use-your-own-data.md), or [connect the pack to Claude](connect-an-ontology-to-claude-with-mcp.md).
