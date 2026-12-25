# Learn ontologies in six short lessons

You'll take a table of three services, turn it into a tested ontology, and end up with an agent that answers from your own data. Each lesson takes a few minutes. The first five share one small example, and the sixth uses a messier file, closer to a real one.

You need Python 3.10 or later and a terminal, on Windows, macOS or Linux. You don't need a database, an API key or any background in logic.

1. [Do you need an ontology?](when-do-you-need-an-ontology.md) Decide, then set up the example.
2. [Classes, instances and relations](classes-instances-relations.md) Read what the kit wrote.
3. [Competency questions](competency-questions.md) Write a question and test its answer.
4. [OWL and SHACL](owl-versus-shacl.md) Break a rule and read the report.
5. [Evidence and unknown answers](evidence-and-unknowns.md) Tell "no" apart from "not in the data".
6. [Use your own data](use-your-own-data.md) Bring a CSV and connect Claude.

The project's tests run each `ontokit` command in these lessons and compare the result with the output you see here.

Stuck on a word? It's probably in the [glossary](../glossary.md).

## Before you decide

- [Do AI agents need an ontology?](../questions/do-ai-agents-need-an-ontology.md)
- [Does it make them more accurate?](../questions/does-an-ontology-make-agents-more-accurate.md) We tested it.
- [What is the difference between an ontology and a knowledge graph?](../questions/ontology-vs-knowledge-graph.md)
- [Ontology, taxonomy or database schema?](../questions/ontology-vs-taxonomy-vs-schema.md)
- [How do I give Claude an ontology over MCP?](../questions/connect-an-ontology-to-claude-with-mcp.md)

## When you want more

- [Identifiers](rdf-identifiers.md): why names make bad keys
- [Extracting facts from text](extraction.md) without letting a model write to your data
- [Three stories](../stories/README.md) about teams that disagreed on a word
- [A short history of ontology](../history/README.md)
- [Diagrams](infographics.md) you can reuse in a talk (on GitHub)
- Larger examples: [life-science annotations](../../examples/life-science-annotations/README.md) and [consulting evidence](../consulting/README.md)
