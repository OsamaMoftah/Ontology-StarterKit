# Glossary pack

The project's [glossary](../../docs/glossary.md) is an ontology you can query. It was made from [glossary.csv](glossary.csv) with the same command you would use on your own data:

```bash
ontokit init my-glossary --csv examples/glossary/glossary.csv --class Term --key term --link related=Term
```

The question texts and one comment were then edited by hand. Ask it something:

```bash
ontokit query examples/glossary record-details --input term=SHACL
ontokit query examples/glossary with-related --input related=Ontology
```

Give it to an agent:

```bash
claude mcp add ontology-glossary -- "$PWD/.venv/bin/ontokit" serve "$PWD/examples/glossary"
```

Each definition was written for this project. Where a term comes from a standard, `source` links to it; ask `missing-source` for the rest.

## Change a term

1. Edit `glossary.csv` and `data/valid.ttl` together. A test fails if they differ.
2. Run `ontokit test examples/glossary --update` and read the diff.
3. Run `python scripts/render_glossary.py` to update the glossary page.
