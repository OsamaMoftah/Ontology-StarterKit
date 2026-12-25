# Do you need an ontology?

If one team owns the data and everyone agrees what the columns mean, you don't. A tidy table and a short README will serve you better.

You start to need one when meaning gets lost on the way between people, systems or agents. These are the usual signs:

| What you notice | What is missing |
| --- | --- |
| Sales and support report different numbers of customers | A shared definition of "customer" |
| Someone has to explain a column in chat, again | The meaning, stored next to the data |
| Joining two systems on a name creates duplicates | An identifier that doesn't change |
| An agent fills an empty cell with a guess | A rule for what "empty" means |

An ontology writes down what kinds of things you have, how they connect, and what the words mean. This kit adds rules for the data and tests for the answers.

There is a price: somebody has to keep it up to date. If nobody will, stop here. An out-of-date definition does more harm than none.

## Set up the example

Clone and install the kit:

<!-- skip -->
```bash
git clone https://github.com/OsamaMoftah/Ontology-StarterKit.git
cd Ontology-StarterKit
python3 -m venv .venv
source .venv/bin/activate
pip install -e '.[mcp]'
```

Save this table as `services.csv`. It lists three services at a made-up company, and nobody has said who owns Reports.

<!-- write -->
```csv title="services.csv"
id,name,owner,launched
payments,Payments API,Team Aurora,2025-03-01
search,Search API,Team Borealis,2025-09-15
reports,Reports,,2026-01-20
```

Turn it into an ontology:

```bash
ontokit init catalog --csv services.csv --class Service --link owner=Team
```

```text
Created catalog with 5 questions: all-records, record-details, by-owner, with-owner, missing-owner
...
Next: ontokit test catalog
```

`--class Service` says what a row describes. `--link owner=Team` says an owner is a team, a thing of its own, and not just some text in a cell.

## Ask it something

```bash
ontokit query catalog missing-owner
```

```json
[
  {
    "id": "reports",
    "name": "Reports"
  }
]
```

You could have spotted that in a three-row table. The point is that an agent now gets the same answer every time, from a question you can test.

Next: [classes, instances and relations](classes-instances-relations.md).
