# Why names make bad identifiers

Names change, repeat and get misspelled. If a name is what connects your records, every one of those breaks something. Give each thing an identifier that never changes, and store the name as a fact about it.

RDF, the data model behind ontologies, uses web-style addresses for this. They're called IRIs:

```turtle
<https://example.org/catalog/id/Service/payments> ex:name "Payments API" .
```

The address doesn't have to open a page. It has to be unique and stay the same. Starting it with a domain you control keeps it from clashing with anyone else's.

## See one

```bash
ontokit query examples/business-projects services
```

```json
[
  {
    "service": "https://ontology-starterkit.dev/business/SemanticAPI",
    "name": "Semantic API"
  }
]
```

Rename the service and its address stays put, so everything that links to it still works.

## When two systems describe the same thing

"Team Aurora" in one export and "Aurora" in another may be one team, or two. Matching names is a guess. Record the match as a decision: which identifiers you joined, who decided, and when. Keep the original identifiers, because some matches turn out to be wrong.

The kit has a [small example](../../examples/business-projects/README.md) that sends doubtful matches to a person.

## A warning about `ontokit init`

When you use `--link owner=Team`, the kit builds each team's identifier from its name, because a CSV rarely has anything better. If your source has a team ID, link that column instead.
