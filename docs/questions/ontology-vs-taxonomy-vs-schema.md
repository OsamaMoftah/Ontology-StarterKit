# Ontology, taxonomy or database schema: which do you need?

Use a taxonomy to sort things, a database schema to store them, and an ontology to say what they mean and how they relate across systems. Start with the simplest one that answers your question.

| | Taxonomy | Database schema | Ontology |
| --- | --- | --- | --- |
| Answers | What kind of document is this? | What columns does this table have? | What does "owner" mean, and what follows from it? |
| Relations | Broader and narrower | Keys between tables | Any named relation |
| Missing data | Not covered | Usually `NULL`, which each query must handle | Unknown, not false |
| Common formats | SKOS, spreadsheets | SQL | OWL, with SHACL for rules |
| Works best for | Search, tagging, navigation | One application | Several systems, teams or agents |

They work together. A schema stores your services, a taxonomy sorts them by type, and an ontology links both to teams and incidents.

## Signs that you have outgrown a schema

- Two systems use the same word for different things, such as "customer".
- The meaning of a column is explained in a chat message.
- You join data on names because no shared identifier exists.
- An agent needs instructions for every table.

## Signs that you have not

- One application owns the data.
- The questions are totals and trends.
- Nobody has time to keep definitions up to date. An ontology that nobody maintains misleads people.

Next: [when do you need an ontology?](../learn/when-do-you-need-an-ontology.md), or read the story of [three teams with three meanings of "customer"](../stories/three-teams-three-customers.md).
