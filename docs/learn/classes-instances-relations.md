# Classes, instances and relations

Four words cover most of what you'll read in an ontology. Here they are in the table from [lesson 1](when-do-you-need-an-ontology.md):

![Two classes, Service and Team, joined by the relation "owner". Below them, the Payments API is a Service and Team Aurora is a Team, joined by the same relation. The launch date is a plain value.](../../media/site/classes-and-instances.svg)

| Word | Meaning | In the example |
| --- | --- | --- |
| Class | A kind of thing | Service, Team |
| Instance | One particular thing | the Payments API, Team Aurora |
| Relation | A link between two things | a service has an *owner*, which is a team |
| Attribute | A plain value | a service *launched* on 2025-03-01 |

The kit puts the kinds in `catalog/ontology.ttl` and the particular things in `catalog/data/valid.ttl`. Open the second file and find Payments:

```turtle
<https://example.org/catalog/id/Service/payments> a ex:Service ;
    ex:id "payments"^^xsd:string ;
    ex:launched "2025-03-01"^^xsd:date ;
    ex:name "Payments API"^^xsd:string ;
    ex:owner <https://example.org/catalog/id/Team/Team%20Aurora> .
```

This is Turtle, a text format for facts. Read it as a list: this thing is a Service, its id is "payments", it launched on that date, and its owner is that other thing. The address in angle brackets is the thing's identifier. `a` is short for "is a".

Look at the last line. The owner is an identifier too. That is what `--link` did, and it means a team can have facts of its own.

## Break it

Open `catalog/data/valid.ttl` and change the label `"Team Aurora"` to `"Team Dawn"`. Leave the address alone. Then ask who owns what:

<!-- run: sed -i 's/"Team Aurora"/"Team Dawn"/' catalog/data/valid.ttl -->
```bash
ontokit query catalog by-owner
```

```json
[
  {
    "id": "payments",
    "owner_Team": "Team Dawn"
  },
  {
    "id": "search",
    "owner_Team": "Team Borealis"
  }
]
```

One edit, and every service that team owns shows the new name, because the link points at the team and not at its label. In a spreadsheet you'd be doing find and replace.

Leave the change in place. The next lesson catches it.

## A mistake to avoid

Don't make a class for each thing. "Team Aurora" is a team, so it's an instance. If you'd ever say "there are three of them", you're probably looking at a class.

Next: [competency questions](competency-questions.md).
