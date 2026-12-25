# Ontology, taxonomy or database schema?

A taxonomy sorts things. A database schema stores them. An ontology says what they mean and how they relate, across more than one system. Pick the simplest one that settles your problem.

| Compare | Taxonomy | Database schema | Ontology |
| --- | --- | --- | --- |
| Question it answers | What kind of document is this? | Which columns does this table have? | What counts as an owner? |
| Shape | A tree, broad to narrow | Tables and keys | Things and named links |
| A gap means | Nothing in particular | `NULL`, and each query deals with it | Unknown |
| Typical format | A spreadsheet, or SKOS | SQL | OWL, often with SHACL rules |
| Best at | Search filters, tags, menus | Running one application | Sharing meaning between systems |

They work well together. A company might store invoices in a database, tag them with a taxonomy, and use an ontology to say that a "customer" on an invoice is the same thing as an "account" in the sales system.

## You have outgrown the schema when

- two systems use one word for different things
- the real meaning of a column lives in someone's head
- you join on names, because there's no shared identifier
- you explain every table to your agent, one prompt at a time

## Stay with the schema when

- one application owns the data
- your questions are totals and trends
- nobody has time to maintain definitions

Read [three teams, three customers](../stories/three-teams-three-customers.md) to see how the first of these goes wrong, or [decide whether you need an ontology](../learn/when-do-you-need-an-ontology.md).
