# How do I give Claude an ontology over MCP?

Run a small server that offers Claude a fixed list of questions. MCP, the Model Context Protocol, is an open standard that lets Claude and other agents use outside tools. This kit has such a server built in, and it runs on your own computer.

## Try it now

You need the kit [installed](../learn/when-do-you-need-an-ontology.md#set-up-the-example) and Claude Code. The kit's own glossary comes with it and makes a good first test. From the folder that holds `.venv`:

<!-- skip -->
```bash
claude mcp add ontology-glossary -- "$PWD/.venv/bin/ontokit" serve glossary
```

On Windows, use `"$PWD\.venv\Scripts\ontokit.exe"` for the path.

Start Claude Code and ask: "Using the glossary, what's the difference between OWL and SHACL?"

Claude looks up both terms and answers from their definitions. You can run the same lookup yourself:

```bash
ontokit query glossary record-details --input term=SHACL
```

```json
[
  {
    "term": "SHACL",
    "definition": "The W3C language for checking RDF data against rules.",
...
  }
]
```

For Claude Desktop, Cursor and other clients, copy the [JSON settings](../learn/use-your-own-data.md#connect-an-agent).

## What Claude can do

| Tool | Use |
| --- | --- |
| `list_packs` | See which questions exist and what each one needs |
| `query` | Ask one, and get rows, evidence and notes back |
| `validate` | Check the data against its rules |

That's all of it. Claude can't change your data or run a query you didn't write.

## Why a fixed list?

You could let Claude write its own queries, and for exploring data you probably should. A fixed list is better when the answers matter:

- You can test every question before anyone asks it.
- You know exactly what an agent can see.
- The same question returns the same rows on Monday and on Friday.

The price is that Claude can only answer what you prepared. When no question fits, the server's instructions tell it to say so.

## Before you connect real data

- The server has no sign-in. Keep it on your machine and off the network.
- Whatever a question returns goes to the model. Leave out columns it shouldn't see.
- Claude can still misread an answer. Ask it to show the evidence.

Next: [make a pack from your own CSV](../learn/use-your-own-data.md).
