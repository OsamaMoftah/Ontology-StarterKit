# Do AI agents need an ontology?

Most don't. An agent that reads one well-named table, or searches a pile of documents, gets by without one. It starts to pay off when somebody acts on the answer, and has to be able to check it.

## What changes with one

Take "Who owns the Reports service?", asked of a table where that cell is empty.

| Step | With only the table | With a small ontology |
| --- | --- | --- |
| Reading `owner` | Is it a person, a team or a cost centre? The agent decides | The model says it's a team |
| Getting the data | The agent writes a new query each time | It picks a question somebody has tested |
| Meeting the empty cell | It might say "nobody", or pick the likeliest team | It gets a record with no owner, and reports that |
| When somebody edits the data | You find out from a wrong answer | A test fails |

A good model will often get this right from the table alone. The ontology matters for the times it doesn't, because those look exactly like the times it does.

## What doesn't change

The agent can still pick the wrong question, misread a result or ignore it. An ontology also repeats whatever errors are in your data. It narrows the room for mistakes and gives you something to check.

## Try something simpler first

- **One table, one team?** Rename the columns and describe them.
- **Looking things up in documents?** Use search.
- **People disagree about words?** Write a glossary.
- **Totals and trends from a warehouse?** Use tested SQL or a metrics layer.

If you've done that and answers still go wrong over meaning, an ontology is the next step.

## Test it on your own data

Don't take our word for it. In [our own small test](does-an-ontology-make-agents-more-accurate.md), an agent did just as well with the plain table. Yours may be messier.

1. Collect ten questions your agent has got wrong, or that you'd hate it to get wrong.
2. Write down the right answers.
3. Ask each one five times, with and without the ontology.
4. Count.

If the numbers don't move, you've saved yourself the upkeep.

Next: [build one from a CSV](../learn/use-your-own-data.md), or [connect one to Claude](connect-an-ontology-to-claude-with-mcp.md).
