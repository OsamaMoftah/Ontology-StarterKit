# A short history of ontology

Ontology began as a branch of philosophy, the study of what exists. Computer scientists borrowed the word. In software, it has always been about one practical problem: getting people and machines who have never met to mean the same thing by a word.

## Libraries and labs got there first

**1960.** The US National Library of Medicine publishes [Medical Subject Headings](https://www.nlm.nih.gov/mesh/introduction.html), a controlled list of terms for indexing medical literature. A paper filed under one agreed heading can be found by someone who would have called it something else.

**1993.** Tom Gruber describes an ontology as an explicit [specification of a conceptualization](https://tomgruber.org/writing/ontolingua-kaj-1993/). It's a mouthful, and people still quote it. In plain words: write down what you think exists, precisely enough that software can use it.

**1998 to 2000.** Biologists studying different organisms start the [Gene Ontology](https://www.geneontology.org/docs/ontology-documentation/), so that a finding about a yeast gene can be compared with one about a mouse. It is still in use.

## The web gets standards

**1999.** W3C recommends [RDF](https://www.w3.org/press-releases/1999/rdf/), which writes every fact as a subject, a predicate and an object.

**2004.** [OWL](https://www.w3.org/TR/owl-features/) adds classes and logic, so software can draw conclusions.

**2008.** [SPARQL](https://www.w3.org/TR/rdf-sparql-query/) gives everyone the same way to ask questions.

**2017.** [SHACL](https://www.w3.org/TR/2017/REC-shacl-20170720/) gives them a standard way to check the data. This kit uses all four.

## Business picks up the idea

**2011.** Search engines launch [Schema.org](https://search.googleblog.com/2011/06/introducing-schemaorg-search-engines.html), a shared vocabulary for describing web pages.

**2012.** Google introduces its [Knowledge Graph](https://blog.google/products/search/introducing-knowledge-graph-things-not/) with the line "things, not strings", and makes the term famous.

## Then language models

**2024.** Microsoft publishes [GraphRAG](https://www.microsoft.com/en-us/research/blog/graphrag-unlocking-llm-discovery-on-narrative-private-data/), which uses a graph to give a language model better context. Later that year, Anthropic introduces the [Model Context Protocol](https://www.anthropic.com/news/model-context-protocol), and agents get a common way to reach outside tools.

A language model writes fluently about things it has no facts for. That makes an old question urgent again: who says what this word means, and can we check?

## Read more

These pages go further into each field, with sources: [business](ontology-in-business.md), [life sciences](ontology-in-life-sciences.md), [AI](ontology-in-ai.md), and a [timeline](timeline.md) that puts them side by side.
