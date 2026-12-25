# How do I give Claude an ontology over MCP?

Put the ontology behind an MCP server that offers a fixed list of questions. MCP, the Model Context Protocol, is an open standard that lets Claude and other agents call tools. This kit includes such a server, and it runs on your own machine.

## Try it with the bundled glossary

[Install the kit](../../README.md#quick-start), then run this from the cloned folder:

```bash
claude mcp add ontology-glossary -- "$PWD/.venv/bin/ontokit" serve "$PWD/examples/glossary"
```

Start Claude Code and ask: "Using the glossary, what is the difference between OWL and SHACL?"

For Claude Desktop, Cursor and other clients, use the [JSON configuration](../learn/use-your-own-data.md#connect-an-agent).

## What the agent can do

| Tool | What it does |
| --- | --- |
| `list_packs` | Lists the questions, and the inputs each one needs |
| `query` | Answers one question, with evidence, notes and sources |
| `validate` | Checks the data against its rules |

## Why not let the agent write its own queries?

It could, and for exploring data that may be better. Fixed questions have three advantages when answers matter: you can test each one, you know which data an agent can ask for, and the same question gives the same rows. The cost is that the agent can answer only what you prepared. If no question fits, it is told to say so.

## Limits

- The server has no sign-in. Run it locally, and do not expose it to a network.
- The agent sees everything the questions return, so leave out data it should not have.
- The model can still misread an answer. Ask it to show the evidence.

Next: [make a pack from your own CSV](../learn/use-your-own-data.md).
