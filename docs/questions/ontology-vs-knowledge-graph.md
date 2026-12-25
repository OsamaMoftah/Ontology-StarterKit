# What is the difference between an ontology and a knowledge graph?

An ontology says what kinds of things there are and how they can connect. A knowledge graph holds the things themselves. "A team can own a service" belongs in the ontology. "Team Aurora owns the Payments API" belongs in the graph.

| | Ontology | Knowledge graph |
| --- | --- | --- |
| Holds | Kinds, relations and what they mean | Particular things and their links |
| Changes | Seldom, and after a discussion | Whenever the facts do |
| Size | Often tens or hundreds of terms | Up to billions of facts |
| Closest thing you know | The column headings and their documentation | The rows |

People mix the terms up all the time, and some use "ontology" for both. When someone says their company has one, ask which part they mean.

## See both in one answer

The kit comes with a tiny example. Ask who manages the team working on a project, and ask for the evidence:

```bash
ontokit query examples/hello-ontology manager --evidence
```

```json
{
...
  "rows": [
    {
      "person": "https://ontology-starterkit.dev/hello/Maya",
      "personName": "Maya Chen"
    }
  ],
  "evidence": [
...
      [
        "https://ontology-starterkit.dev/hello/Maya",
        "https://ontology-starterkit.dev/hello/manages",
        "https://ontology-starterkit.dev/hello/Aurora"
      ],
...
}
```

*Maya manages Aurora* is a fact from the graph. What `manages` means, and that only a person can do it to a team, comes from [the ontology](../../examples/hello-ontology/ontology.ttl).

## Can you have one without the other?

Yes. Many graph databases run on labels and habit, which works while the people who chose the labels are around. An ontology with no data can still settle an argument about definitions.

You want both when people or agents who weren't in the room have to use the graph.

## And GraphRAG?

GraphRAG is a way to fetch context for a language model by following links in a graph. It can use an ontology and often doesn't.

Next: [classes, instances and relations](../learn/classes-instances-relations.md).
