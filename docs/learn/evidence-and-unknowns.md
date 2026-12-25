# Evidence and unknown answers

An answer should identify the assertions that support it, the data version and the limitations. If no supporting assertion is retrieved, return “Insufficient evidence in this dataset.” Do not turn absence into a negative fact and do not let a language model invent a citation.

Use `ontology_starterkit.evidence.build_answer` for this contract. It rejects evidence IDs outside the retrieved set and deduplicates citations.

The helper returns `unverified` for cited text: ID membership and supplied paths
do not establish that the text follows from the graph or its source records.
It returns `insufficient-evidence` when citations or requested paths are missing.
For a reviewed evaluation set, `assess_answer` keeps citation membership, graph
path validity, source review (`supported`, `unknown`, `conflicting`, or `stale`),
and answer correctness as separate fields. See
[`expected/evidence-assessment.json`](../../examples/consulting-evidence-room/expected/evidence-assessment.json).
Offset spans use `source-id@start:end` and are checked against the supplied
source document before a record can claim verified source support. External
scientific and editorial review is tracked in
[`domain-review-register.yaml`](../reviews/domain-review-register.yaml).

## Try, break, explain

Run `python -m ontology_starterkit.cli eval examples/consulting-evidence-room claim-status` and inspect the explicit `has-evidence` and `no-evidence` rows. Then call `build_verified_answer` with a citation whose graph path is absent; it returns `insufficient-evidence` even when the caller supplied an entity ID. With a path that does exist, it returns `unverified`: a real path does not show that the answer text follows from it. This checks graph-path membership, not whether a source document is scientifically or legally authoritative.
