# Extract facts from text without trusting the model

A language model can read a paragraph and propose facts. It shouldn't be the one to file them. Let it suggest, check each suggestion against your ontology, and have a person approve what goes in.

The kit has a small lesson for this. It uses fixed rules in place of a model, so it runs offline and gives the same result every time. The checks are the part to study, and they'd be the same for a real model.

## Run it

This lesson is a script in the repository, so [clone it](https://github.com/OsamaMoftah/Ontology-StarterKit) and install it with `pip install -e .` first.

<!-- skip -->
```bash
python scripts/run_extraction_lesson.py examples/life-science-annotations/extraction-lesson.yaml
```

The input is one made-up sentence: "Synthetic protein A participates in Synthetic stress response." For each thing it finds, the lesson reports something like this:

```json
{
  "text": "Synthetic protein A",
  "start": 0,
  "end": 19,
  "class_id": "GeneProduct",
  "source_id": "passage-001",
  "model": "deterministic-rule-v1",
  "confidence": 1.0
}
```

## What gets checked

1. **Is it in the text?** `start` and `end` must point at those exact words. An invented quote fails here.
2. **Is it a kind of thing we know?** `class_id` must be a class on the allowed list.
3. **Does it follow the rules?** The proposed facts have to pass the pack's SHACL rules.
4. **Has a person agreed?** The output is a list of changes to review, marked `trusted_write_required`. Nothing is saved.

Ignore `confidence` when you decide. A model can be very sure and wrong.

## Break it

Copy the example file, delete "Synthetic protein A" from `allowed_terms`, and run it on the copy. The protein is gone from the candidates, because the lesson only looks for terms on the list.

The proposed facts at the end don't change. They're a fixed example, so you can see what a reviewer would get. Building them from the candidates is the part you'd write for your own data. Read the [example's notes](../../examples/life-science-annotations/README.md) for how sources and review status are stored.
