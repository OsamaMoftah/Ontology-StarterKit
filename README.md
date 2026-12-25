# Ontology StarterKit

![A CSV of services and owners becomes a tested ontology. An agent then answers that Team Aurora owns Payments, and that Reports has no owner on record.](media/hero/readme-hero.png)

**Give your AI agent answers you can test.** Read the lessons and try it on the [website](https://osamamoftah.github.io/Ontology-StarterKit/).

[![Python checks](https://github.com/OsamaMoftah/Ontology-StarterKit/actions/workflows/python-checks.yml/badge.svg)](https://github.com/OsamaMoftah/Ontology-StarterKit/actions/workflows/python-checks.yml) [![Python](https://img.shields.io/badge/python-3.10%2B-blue)](pyproject.toml) [![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Turn a CSV into a small ontology, test it like code, and let Claude or any other MCP client ask it questions. It runs on your laptop, with no database and no API key.

```console
$ ontokit init catalog --csv services.csv --class Service --link owner=Team
Created catalog with 5 questions: all-records, record-details, by-owner, with-owner, missing-owner

$ ontokit test catalog
catalog
  PASS  data follows the rules
  PASS  rules reject data/invalid/missing-key.ttl
  PASS  question all-records
  PASS  question record-details
  PASS  question by-owner
  PASS  question with-owner
  PASS  question missing-owner
7 passed, 0 failed

$ ontokit serve catalog      # your agent can now ask these questions
```

## Why

An agent that reads raw tables has to guess what a column means and which record you mean. An ontology writes that down: the kinds of things you have, how they connect, and what valid data looks like. This kit adds the part that is usually missing, which is tests.

- **Rules** say what valid data looks like, and a bad example proves they work.
- **Questions** are fixed queries with expected answers, so a change in meaning fails a test.
- **Unknown stays unknown.** `missing-owner` lists what the data does not say.

An ontology does not stop an agent from making mistakes, and in [our test](evals/agent-comparison/README.md) on two small tables it made an agent no more accurate. It gives you answers you can test, trace and limit.

## Quick Start

Only want to use the kit? You need no clone. In a [virtual environment](https://osamamoftah.github.io/Ontology-StarterKit/learn/when-do-you-need-an-ontology/#set-up-the-example), run this and go to step 3:

```console
pip install "ontology-starterkit[mcp] @ https://github.com/OsamaMoftah/Ontology-StarterKit/archive/refs/heads/main.zip"
```

### 1. Clone the repository

```bash
git clone https://github.com/OsamaMoftah/Ontology-StarterKit.git
cd Ontology-StarterKit
```

### 2. Install

```bash
python3 -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e '.[mcp]'
```

### 3. Create a pack from your data

```bash
cat > services.csv <<'CSV'
id,name,owner,launched
payments,Payments API,Team Aurora,2025-03-01
search,Search API,Team Borealis,2025-09-15
reports,Reports,,2026-01-20
CSV
ontokit init catalog --csv services.csv --class Service --link owner=Team
```

`--link owner=Team` makes each owner a Team of its own instead of a piece of text. Leave out `--csv` to start from a small example.

### 4. Test it

```bash
ontokit test catalog
```

The rules and expected answers are drafted from your rows, so read `catalog/shapes.ttl` and `catalog/expected/` before you rely on them.

### 5. Ask a question

```bash
ontokit query catalog missing-owner
ontokit query catalog record-details --input id=payments --evidence
```

`--evidence` adds the statements in your data that produced each row.

### 6. Work on the kit itself

```bash
pip install -e '.[dev]'
pytest
```

## Connect an agent

`ontokit serve` speaks MCP over standard input and output. For Claude Code, run this from the cloned folder:

```bash
claude mcp add catalog -- "$PWD/.venv/bin/ontokit" serve "$PWD/catalog"
```

Then ask: "Who owns the payments service?" or "Which services have no owner?" For Claude Desktop, Cursor and other clients, see [use your own data](docs/learn/use-your-own-data.md#connect-an-agent).

Each answer comes with the statements behind it and the source of the data. The agent can list questions, fill in their inputs and check the rules. It cannot write data or send its own queries.

## What is in a pack

| File | What it holds |
| --- | --- |
| `ontology.ttl` | Classes and relations, in OWL |
| `shapes.ttl` | Rules for valid data, in SHACL |
| `data/` | Your data, plus examples that must fail |
| `questions.yaml`, `queries/` | Questions in plain words, and their SPARQL |
| `expected/` | The answers each question must return |
| `sources.yaml` | Where the data came from |

These are open W3C formats, so you can move a pack to a graph database later.

## Examples

- [Hello ontology](examples/hello-ontology/README.md): people, teams and projects
- [Glossary](examples/glossary/README.md): the words used here, as an ontology an agent can query
- [Business projects](examples/business-projects/README.md): who owns what
- [Quality and supply impact](examples/quality-supply-impact/README.md): what a change affects
- [Evidence room](examples/consulting-evidence-room/README.md): which claims are supported
- [Life-science annotations](examples/life-science-annotations/README.md): evidence behind annotations

Apart from the glossary, all example data is fictional.

## Learn more

- [Learn in six lessons](docs/learn/README.md), and look words up in the [glossary](docs/glossary.md)
- [Do AI agents need an ontology?](docs/questions/do-ai-agents-need-an-ontology.md)
- [Ontology or knowledge graph?](docs/questions/ontology-vs-knowledge-graph.md)
- [Use your own data](docs/learn/use-your-own-data.md)
- [All documentation](docs/README.md), including planning guides and optional Neo4j and LangChain examples

## Status

This is an early starter kit. It suits learning, prototypes and small, reviewed datasets. Evidence shows what your data says, not that it is right. The server has no sign-in, so run it locally.

[Contributions](CONTRIBUTING.md) are welcome. Released under the [MIT License](LICENSE).
