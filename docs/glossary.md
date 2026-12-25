# Glossary of ontology terms

Plain definitions of the words you'll meet, each with an example.

This page is an ontology too. We put the terms in a CSV, ran `ontokit init` on it, and generated what you're reading from the result. You can [connect it to Claude](questions/connect-an-ontology-to-claude-with-mcp.md) and ask about any term, or [see how it's made](../examples/glossary/README.md).

## Agent

Software that uses a language model to choose and run steps, such as calling a tool, to reach a goal.

Example: Claude answering "who owns payments?" by running a named question.

Related: [Named question](#named-question).

## Class

A kind of thing in the model.

Example: Team is a class.

Related: [Ontology](#ontology). Source: <https://www.w3.org/TR/owl2-overview/>

## Closed-world assumption

Reading missing information as false. Most databases and SHACL's required fields work this way.

Example: No owner in the table means there is no owner.

Related: [Open-world assumption](#open-world-assumption).

## Competency question

A question the model must be able to answer, written down before the model is built and kept as a test.

Example: Which services have no owner?

Related: [Named question](#named-question).

## Evidence

The statements in the data that an answer rests on. It shows what the data says, not that the data is right.

Example: payments owner Team Aurora

Related: [Provenance](#provenance).

## GraphRAG

Retrieval for a language model that uses a graph of linked items. It can use an ontology but does not need one.

Example: Following links from a service to its team before writing an answer.

Related: [Knowledge graph](#knowledge-graph). Source: <https://www.microsoft.com/en-us/research/blog/graphrag-unlocking-llm-discovery-on-narrative-private-data/>

## IRI

A web-style address that identifies one thing across files and systems. Its label can change while the IRI stays the same.

Example: https://example.org/id/Service/payments

Related: [RDF](#rdf). Source: <https://www.w3.org/TR/rdf11-concepts/>

## Inference

Deriving a new statement from existing statements and the model's axioms.

Example: Maya is a Manager and every Manager is a Person, so Maya is a Person.

Related: [OWL](#owl). Source: <https://www.w3.org/TR/owl2-overview/>

## Instance

One particular thing of a class.

Example: Team Aurora is an instance of Team.

Related: [Class](#class). Source: <https://www.w3.org/TR/owl2-overview/>

## Knowledge graph

Data stored as things and the links between them. An ontology can say what those things and links mean.

Example: Services, teams and who owns what.

Related: [Ontology](#ontology).

## MCP

Model Context Protocol, an open standard for connecting agents to tools and data.

Example: ontokit serve offers a pack's questions over MCP.

Related: [Agent](#agent). Source: <https://modelcontextprotocol.io/>

## Named question

A question in plain words tied to one fixed query and one expected answer. An agent can run it but cannot change it.

Example: missing-owner

Related: [Competency question](#competency-question).

## OWL

The W3C language for describing classes, relations and what follows from them.

Example: Every Manager is a Person.

Related: [Ontology](#ontology). Source: <https://www.w3.org/TR/owl2-overview/>

## Ontology

A shared, formal description of the kinds of things in a subject and how they connect.

Example: Services, teams, and the rule that a team can own a service.

Related: [Knowledge graph](#knowledge-graph). Source: <https://www.w3.org/TR/owl2-overview/>

## Open-world assumption

Reading missing information as unknown, not false. RDF and OWL work this way.

Example: No owner in the data means the owner is unknown.

Related: [Closed-world assumption](#closed-world-assumption). Source: <https://www.w3.org/TR/owl2-primer/>

## Pack

One folder in this kit holding a model, rules, data, questions and expected answers.

Example: examples/hello-ontology

Related: [Named question](#named-question).

## Property

A named relation or attribute that connects a thing to another thing or to a value.

Example: owner connects a Service to a Team.

Related: [Class](#class). Source: <https://www.w3.org/TR/rdf11-concepts/>

## Provenance

A record of where a statement came from, how it was made and who was responsible.

Example: Imported from services.csv on 1 March by the platform team.

Related: [Evidence](#evidence). Source: <https://www.w3.org/TR/prov-o/>

## RDF

The W3C data model that writes every fact as a subject, a predicate and an object.

Example: payments, owner, Team Aurora

Related: [Statement](#statement). Source: <https://www.w3.org/TR/rdf11-concepts/>

## SHACL

The W3C language for checking RDF data against rules.

Example: Every Service must have exactly one id.

Related: [Shape](#shape). Source: <https://www.w3.org/TR/shacl/>

## SKOS

The W3C vocabulary for word lists, taxonomies and thesauri.

Example: Invoice is narrower than Document.

Related: [Taxonomy](#taxonomy). Source: <https://www.w3.org/TR/skos-reference/>

## SPARQL

The W3C query language for RDF data.

Example: SELECT ?service WHERE { ?service ex:owner ex:Aurora }

Related: [RDF](#rdf). Source: <https://www.w3.org/TR/sparql11-query/>

## Shape

A set of SHACL rules for one kind of thing.

Example: ServiceShape requires an id and allows one owner.

Related: [SHACL](#shacl). Source: <https://www.w3.org/TR/shacl/>

## Statement

One fact with a subject, a predicate and an object. Also called a triple.

Example: payments, owner, Team Aurora

Related: [RDF](#rdf). Source: <https://www.w3.org/TR/rdf11-concepts/>

## Taxonomy

Terms arranged from broad to narrow. It sorts things but does not describe other relations.

Example: Document, then Invoice, then Credit note.

Related: [SKOS](#skos). Source: <https://www.w3.org/TR/skos-reference/>

## Turtle

A readable text format for RDF. Files end in .ttl.

Example: ex:payments ex:owner ex:Aurora .

Related: [RDF](#rdf). Source: <https://www.w3.org/TR/turtle/>
