# What is the difference between OWL and SHACL?

OWL says what things mean. SHACL checks whether your data is good enough to use. You'll often want both, and they treat a missing fact in opposite ways.

![The rule is "every service has an owner", and Reports has none on record. OWL concludes that it has one, but we don't know who. SHACL reports that Reports fails the check.](../../media/site/owl-and-shacl.svg)

| Compare | OWL | SHACL |
| --- | --- | --- |
| Job | Describe meaning, so software can draw conclusions | Check data against rules |
| "Every service has an owner" | Then Reports has an owner. We don't know who. | Reports fails the check |
| Missing data | Unknown | A violation, if you required it |
| Result | New facts | A report |
| In a pack | `ontology.ttl` | `shapes.ttl` |

The second row catches people out. If you write a rule in OWL and wait for an error, you'll wait forever, because OWL sees nothing wrong. Use SHACL when you want data rejected.

The kit runs the SHACL rules. It doesn't run an OWL reasoner, so `ontology.ttl` is there to record meaning for people, agents and other tools.

## Read a rule

This rule is in `catalog/shapes.ttl`:

```turtle
[ sh:datatype xsd:date ;
  sh:maxCount 1 ;
  sh:minCount 1 ;
  sh:path ex:launched ]
```

It says a service has exactly one launch date, and it's a real date. The kit drafted it because every row had one. The `owner` rule has no `sh:minCount`, since Reports had no owner. Decide for yourself whether that's acceptable.

## Break it

In `catalog/data/valid.ttl`, change the Search API's launch date from `"2025-09-15"^^xsd:date` to `"last autumn"`:

<!-- run: cp catalog/data/valid.ttl backup.ttl; sed -i 's/"2025-09-15"^^xsd:date/"last autumn"/' catalog/data/valid.ttl -->
<!-- fails -->
```bash
ontokit test catalog
```

```text
catalog
  FAIL  data follows the rules
        Validation Report
        Conforms: False
        Results (1):
...
        	Focus Node: <https://example.org/catalog/id/Service/search>
        	Value Node: Literal("last autumn")
        	Result Path: ex:launched
        	Message: Value is not Literal with datatype xsd:date
...
```

Reports like this are wordy, so go straight to four lines. *Focus Node* is the thing with the problem, *Value Node* is the bad value, *Result Path* is the field, and *Message* is the reason.

Put the date back before you go on.

<!-- run: mv backup.ttl catalog/data/valid.ttl -->

## Check the rules too

A rule nobody has seen fail might not work. So each pack also keeps bad data in `data/invalid/`, and `ontokit test` fails if the rules let it through.

What SHACL can't do is spot a wrong value of the right type. If someone enters last year's date, it passes.

Next: [evidence and unknown answers](evidence-and-unknowns.md).
