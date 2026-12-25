# What is the difference between an ontology and a knowledge graph?

An ontology says what kinds of things exist and how they can connect. A knowledge graph holds the actual things and their connections. The ontology says "a team can own a service"; the knowledge graph says "Team Aurora owns the Payments API".

| | Ontology | Knowledge graph |
| --- | --- | --- |
| Holds | Classes, relations and their meaning | Particular things and links |
| Changes | Rarely, after a review | Whenever the facts change |
| Size | Often tens or hundreds of terms | Can reach billions of statements |
| Example here | `ontology.ttl` | `data/valid.ttl` |

People use both words loosely. Some call the two together an ontology, and others call them a knowledge graph.

## Do you need both?

A knowledge graph can exist without a formal ontology. Many property graphs have only labels and conventions. That is fine while one team knows what the labels mean. An ontology pays off when others, including agents, have to use the graph without asking that team.

## See the two files

```bash
ontokit query examples/hello-ontology manager --evidence
```

The evidence lists statements from the knowledge graph. The words in them, such as `manages` and `Team`, are defined in [the ontology](../../examples/hello-ontology/ontology.ttl).

GraphRAG is a third thing: a way to retrieve context for a language model from a graph. It can use an ontology but does not need one.

Next: [classes, instances and relations](../learn/classes-instances-relations.md).
