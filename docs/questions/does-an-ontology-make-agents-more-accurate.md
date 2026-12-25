# Does an ontology make AI agents more accurate?

Not in our test. On two small, tidy tables, an agent answered just as well from the plain CSV as it did through this kit. If that describes your data, don't add an ontology to get more answers right.

## What we did

We made up two tables with 24 rows each: services at a company, and products in a warehouse. Then we wrote 20 questions and their answers before running anything. Seven of the questions can't be answered from the data, because a cell is empty, a name is misspelled, or nobody recorded it.

Claude Haiku, a small and fast model, answered all 20 in three set-ups, five times each. That makes 300 answers.

| What the agent had | Right answers | Invented answers |
| --- | --- | --- |
| The CSV files alone | 99 of 100 | 0 |
| The CSV files and a note on each column | 100 of 100 | 0 |
| This kit | 99 of 100 | 0 |

The two mistakes were small. With the CSV alone, one run left a service out of a list of four. With the kit, one run gave the name of the service when the question asked for its owner.

## What it means

A current model reads a clean table of 24 rows very well, empty cells included. One mistake in a hundred is too few to say that any set-up is better than another.

So the kit's value has to come from somewhere else:

- **You can test the answers.** If somebody renames a team, a test fails before your agent repeats it.
- **You can check them.** Each answer lists the statements behind it.
- **You decide what can be asked.** The agent can't write its own query or change the data.

We checked those three by running them. The [lessons](../learn/README.md) let you do the same.

## What this test can't tell you

- The tables were small and clean. We didn't try thousands of rows, several systems, or columns that contradict each other.
- We told the agent that "not in the data" was an allowed answer. Without that hint, it might guess more.
- Each run answered all 20 questions in one go, so the answers within a run aren't independent.
- We used one model. A different one could do better or worse.
- The agent called the kit from the command line, with the same functions and instructions the MCP server uses.
- One run with the kit stopped before it began, because it looked for the questions in the wrong folder. We repeated it with a clearer path.
- We wrote four of the kit's questions by hand to suit this kind of data, and we made the kit. Treat us as biased, and check.

## Check it yourself

The tables, questions, prompt, all 15 sets of answers and the scoring script are [on GitHub](../../evals/agent-comparison/README.md). If you run it on harder data, [tell us what you found](https://github.com/OsamaMoftah/Ontology-StarterKit/issues), especially if it disagrees.
