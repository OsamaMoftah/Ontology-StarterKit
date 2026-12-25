# Changelog

## Unreleased — website corrections and a measured result

- Asked an agent 20 questions with and without the kit, five times each. On two small tables it made no difference to accuracy, so the website and README now promise answers you can test and trace. The questions, answers and scoring script are in `evals/agent-comparison/`.
- The home page shows the exact file its commands use, starts with the install step, and says how to connect an agent. Lessons cover Windows.
- The kit installs without a clone, and the package now includes every example pack, so `ontokit query glossary ...` works anywhere.
- Every page has its own search title and description. Links in text are underlined, faint text is darker, and an accessibility check runs on each change to the site.
- Added an About page, a page on the measurement, three diagrams, a picture for shared links and a useful "not found" page.
- Set the next version to 0.3.0 and added a workflow that can publish it to PyPI. It runs only when a maintainer starts it.

## Unreleased — knowledge area

- Cut the learning path to six lessons that end with your own data connected to an agent. The other lessons, stories and history moved to "Go further".
- Added pages for four common questions: whether agents need an ontology, ontology or knowledge graph, ontology or taxonomy or schema, and connecting an ontology to Claude over MCP.
- The glossary grew from 12 to 26 terms and is now a pack, made with `ontokit init`, that agents can query. `docs/glossary.md` is generated from it.
- Rewrote the lessons, question pages, stories and glossary introduction in plainer words. The six lessons now follow one CSV from start to finish.
- The tests run the lessons' `ontokit` commands in order and compare the output with the page.
- Added a documentation site built from the same Markdown files, with a home page where you can try four real questions. It is published once GitHub Pages is turned on.
- Corrected the sample output in the README.

## Unreleased — create, test and serve

- Added `ontokit init`, which drafts a complete pack from a CSV file or a small starter table.
- Added `ontokit test`, which checks the rules, confirms that bad examples fail, and compares every answer. `--update` accepts reviewed changes.
- Added `ontokit serve`, which starts the MCP server for one pack or a directory of packs. Tools now have descriptions, and `list_packs` returns each question in plain words.
- Questions can take typed inputs, such as "What does the data say about this service?". Each input needs an example, which `ontokit test` runs. `ontokit init` drafts a details question and one question per link.
- Answers now carry evidence: the statements in the data behind each row, notes on what they cannot show, and the sources. Agents always get it; on the command line, use `ontokit query --evidence`.
- `run_named_query` takes `inputs` in place of `parameters`, which it always rejected.
- The installed package now includes the hello pack, so it works without a checkout.
- Rewrote the README around these commands, with a new image that shows a CSV becoming a tested ontology an agent can query. Planning, consulting and history pages stay in the documentation index.

## Unreleased — quick start and trust repairs

- Added the missing `jsonschema` development dependency, so the README's `pytest` step works on a clean install.
- `build_verified_answer` now returns `unverified` instead of `supported`; a valid graph path does not show that the answer follows from it. Use `assess_answer` for a reviewed `supported` status.
- CI now runs the README Quick Start as written, and lock freshness moved to a weekly job so new upstream releases no longer fail unrelated pull requests.
- Added a temporary dependency-audit exception for CVE-2026-150312 in `pypdf`, which arrives through `neo4j-graphrag`. Remove it once `neo4j-graphrag` allows `pypdf` 7.2.0 or later.

## Unreleased — remaining upgrade implementation

- Added bounded named Neo4j query templates, MCP output/deadline limits, real-protocol boundary tests, and replace-style seed deltas.
- Added reviewable business identity reconciliation, evidence-path/source metadata, deterministic extraction with SHACL-gated diffs, executable ROI scenarios, migration checks, generated references, and a synthetic quality/supply impact pack.
- Expanded life-science annotations with pinned identifier metadata, taxon/evidence/review states, and negative fixtures; expanded consulting evidence states and decision packets.
- Added dedicated mobile visual exports, engagement cards, LinkML/adapter guidance, issue forms, lock files, and clean-install documentation.

## Unreleased — independent review corrections

- Fix configured MCP paths, symlink escapes, local SPARQL policy, module CLI,
  duplicate-row evaluations, LinkML namespaces, and blank-node import identity.
- Mark citation records unverified and require explicit experimental Cypher opt-in.
- Correct ontology teaching diagrams, wrap SVG text, and make prose checks advisory.
- Fix relationship queries and add protocol/regression coverage; update Actions
  and optional integration dependencies.
- Record original-plan gaps in the independent review; no new release tag.


## Versioning Policy

Ontology StarterKit follows Semantic Versioning:

- `MAJOR`: Breaking changes to public behavior, CLI contracts, or repository usage expectations.
- `MINOR`: Backward-compatible features and workflow additions.
- `PATCH`: Backward-compatible fixes, hardening, and documentation corrections.

For ontology updates, include a short impact statement in the release notes (for example: validation-only change, schema extension, or breaking semantic change).

## Unreleased

- Added a visual system with eight accessible ontology explainers, three life-science consulting visuals, a gallery, editable source specs and two original editorial illustrations.
- Rewrote Mermaid rendering to preserve dotted instance edges, branch topology, wrapped labels, and accessible title/description IDs; unsupported edges now fail loudly.
- Expanded every domain pack to at least five named competency questions (seven for the consulting pack) with expected fixtures.
- Hardened CLI failure codes, Unicode-safe alias resolution, evidence-path checks, unsafe SPARQL rejection, MCP path boundaries, and lossless RDF term seeding.
- Added sourced ontology history, fictional business and life-science workshop stories, a deterministic Markdown link checker, and core-only optional-dependency skips.
- Tightened public documentation wording around the ontology examples without changing their schema or data contracts.

## 0.2.0 - 2026-09-16

- Added an offline CLI for discovering packs, SHACL validation, named queries and fixture evaluations.
- Added self-contained hello, business-project, life-science annotation and consulting evidence-room packs with invalid fixtures, evidence metadata and competency questions.
- Added deterministic evidence, extraction-contract and reviewed alias helpers, plus an optional bounded MCP adapter.
- Added opt-in local Neo4j Compose readiness and idempotent, local-only RDF seed commands.
- Added PyYAML type stubs to the development environment so CI type checks are consistent across Python versions.
- Added accessible SVG diagram generation, learning lessons, ontology history, glossary and a 12-case life-sciences consulting catalogue.
- Added packaging, Ruff, mypy, Just, citation, issue-template and ownership metadata for maintainers.
- Hardened the optional LangChain/Neo4j example against procedure calls, unbounded paths, Cartesian patterns, ambient settings and timeout leaks.

- Fixed broken `file://` links in `docs/for-startups/30-day-sprint.md` and `docs/for-product-managers/roi-calculator/README.md` that pointed to a contributor's local filesystem path.
- Corrected the ROI template's cost model: `C_upfront` is now explicitly derived from build-phase costs, the worked example's Executive Summary Table now reconciles arithmetically with the stated formulas, and payback period is no longer shown as horizon-dependent.
- Added sourced links and an explicit "opinionated default, not a benchmark" framing to the decision framework, and reconciled its OWL-reasoning claims with the fact this repo's shipped ontology example is SHACL-only.
- Added `docs/README.md` as a documentation index and cross-linked the product-manager templates to each other.
- Reframed the 30-day sprint guide as a suggested plan rather than an implied case study.

## 0.1.0 - 2026-04-27

- Renamed the project to Ontology StarterKit and aligned repository-facing terminology with the new identity.
- Added open-source publication essentials, including licensing, contribution guidance, a code of conduct, a security policy, `.gitignore`, and `.env.example`.
- Refined the LangChain KG-RAG example with stronger configuration handling, structured logging, validation guardrails, and comprehensive docstrings.
- Added runnable ontology assets, automated tests, and CI workflows that validate both Python and ontology components.
- Revised documentation so user-facing guidance is precise, technically accurate, and consistent with the implemented repository state.
