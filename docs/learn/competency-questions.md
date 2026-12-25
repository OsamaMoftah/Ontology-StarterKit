# Competency questions

A competency question is one your ontology has to answer. Write a few before you add any classes, and you'll know what to model and when to stop.

"Which services have no owner?" is a good one. It has a definite answer, and somebody will act on it. "Tell me about our services" isn't, because you can't say whether an answer is right.

In this kit, each question comes with a fixed query and an expected answer. That makes it a test.

## Run the tests

In [lesson 2](classes-instances-relations.md) you renamed a team. Now see who notices:

<!-- fails -->
```bash
ontokit test catalog
```

```text
catalog
  PASS  data follows the rules
  PASS  rules reject data/invalid/missing-key.ttl
  PASS  question all-records
  FAIL  question record-details
...
  FAIL  question by-owner
        missing: [{"id": "payments", "owner_Team": "Team Aurora"}]
        unexpected: [{"id": "payments", "owner_Team": "Team Dawn"}]
  FAIL  question with-owner
...
4 passed, 3 failed
```

The data is still valid. The *answers* changed, and three questions say so. If a team really had changed its name, you'd accept the new answers with `ontokit test catalog --update` and read the diff. This was only an exercise, so change the label back to `"Team Aurora"`.

<!-- run: sed -i 's/"Team Dawn"/"Team Aurora"/' catalog/data/valid.ttl -->

## Write your own

Say you want to know which services launched before 2026. It takes four small steps.

**1. Write the query**, in SPARQL:

<!-- write -->
```sparql title="catalog/queries/launched-before-2026.rq"
PREFIX ex: <https://example.org/catalog/>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
SELECT ?id ?launched WHERE {
  ?service a ex:Service ; ex:id ?id ; ex:launched ?launched .
  FILTER(?launched < "2026-01-01"^^xsd:date)
} ORDER BY ?id
```

Words that start with `?` are blanks for the query to fill in.

**2. Write the answer you expect**, by hand, before you run anything:

<!-- write -->
```json title="catalog/expected/launched-before-2026.json"
[
  {"id": "payments", "launched": "2025-03-01"},
  {"id": "search", "launched": "2025-09-15"}
]
```

**3. Put the question in plain words** at the end of `catalog/questions.yaml`. This is the text an agent reads when it picks a question.

<!-- append -->
```yaml title="catalog/questions.yaml"
- id: launched-before-2026
  question: Which services launched before 2026?
  query: queries/launched-before-2026.rq
```

**4. List both files** in `catalog/manifest.yaml`, one line under `queries` and one under `expected`:

<!-- run: sed -i -e '/^queries:/a\  launched-before-2026: queries/launched-before-2026.rq' -e '/^expected:/a\  launched-before-2026: expected/launched-before-2026.json' catalog/manifest.yaml -->
```yaml
queries:
  launched-before-2026: queries/launched-before-2026.rq
expected:
  launched-before-2026: expected/launched-before-2026.json
```

Then test:

```bash
ontokit test catalog
```

```text
catalog
...
  PASS  question launched-before-2026
...
8 passed, 0 failed
```

A passing test means the answer hasn't changed. It can't tell you whether you asked the right question. For that, show the list to someone who'll use the answers.

Next: [OWL and SHACL](owl-versus-shacl.md).
