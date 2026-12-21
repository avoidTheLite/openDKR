---
name: knowledge-model
version: "0.1"
status: proposed
domain_id: dkr
feature_id: knowledge
---
# OpenDKR knowledge specification

A repository can describe an area of knowledge without owning any software. Any subject or file format is eligible. Give each governed item an identity, a description, a domain and a way to find its authoritative content. An item may begin with no links. Add relationships as evidence becomes available.

The default installation places these rules under `dkr/knowledge/`. The host chooses the installation root and content tree. An exported knowledge document is one view of that tree. Existing Markdown, assets and databases stay where their owners maintain them. No additional canonical copy of a domain document is required.

## Core contract

The versioned document contains records and links. See [schema.json](schema.json) for structural requirements and [rules.json](rules.json) for the default vocabulary and policy. The [reference validator](model.py) also checks graph and storage invariants. Run it on an authorized, resolved set of records. Separate documents are independent ID scopes until assembled. A host combining instances must qualify conflicting IDs before validation.

| Field | Meaning |
|---|---|
| id | Stable within the assembled graph. Preserve existing qualified IDs. A file move or storage change keeps the ID. |
| kind | Semantic role such as source, dataset, entity, assertion, requirement, validation or assessment. A profile can add kinds. |
| domain | Owning knowledge area. Product, feature and workflow are optional. |
| title | Short human-readable explanation. Profiles can require richer descriptions. |
| content | Exactly one inline JSON value or one locator with a revision and optional selector. |
| meta | Optional domain properties such as coverage, source form, uncertainty, native type or review state. Keep the payload in content. |
| link | An outgoing relationship identified by from, rel and to. Label its basis declared, derived or discovered. Put use-specific properties such as citation role or test context on the link. |

The default profile permits standalone items and multiple parents. Contains means membership. DerivedFrom records lineage. Both relations must separately form acyclic graphs. References can form cycles. Supports and contradicts preserve disagreements. A citation may merely reference a source. Discovered relationships are leads requiring assessment before reliance. An implementation link, a validation link and a passing result describe different facts. Missing evidence remains unknown. No parent, provider or test suite grants automatic approval.

## Storage and identity

| Choice | Intended use | Example |
|---|---|---|
| Inline | Small, stable, reviewable values the repository may retain | Unit definitions |
| Repository reference | Files already governed in the repository, including small CSVs, Markdown or binaries | repo://domain/terms.csv |
| Database reference | Frequently changing, large or queryable data with a stable selector | db://catalog/population |
| External reference | Remotely owned material | https://archive.example.org/register |

An installation chooses the retention threshold. The example sets 4,096 bytes for the canonical JSON representation of a single inline value, including JSON string delimiters, excluding the record envelope. Use UTF-8, sorted keys, compact separators and literal Unicode as implemented by model.py. Reject over-budget inline payloads and retain a reference instead. This limit applies only to inline JSON. Repository files have no size limit imposed by this contract. A host can serialize an arbitrary format in a referenced file and describe how to interpret it in metadata.

Use repository and database authorities as logical registry names. Keep credentials and runtime connections outside the graph. The default profile disallows query strings and fragments in locators. Use a selector for a page, row, native key or use case. A revision can identify a commit, observation, snapshot or explicit unversioned state. An unversioned link is a lead with no reproducibility guarantee. A view of an existing source can have a distinct selector. When two records point at the exact same locator, revision and selector, select one owner and cite it from both contexts.

A host controls access and reuse rights before a record enters a pack. The reference implementation reads only provided JSON. It neither resolves locators nor grants access. Equal text is insufficient proof of equal identity. Checking duplicate references does not detect redirects, alternate URLs or independently copied prose.

## Content packs

1. Resolve eligible records using the instance's normal routing, draft exclusions and access checks. Select one or more known roots.
2. Follow outgoing declared and derived links for relations listed in follow. By default these are references, derivedFrom and requires. Collection membership does not pull in every item. Other links remain visible with out-of-scope IDs listed in outside.
3. Emit one record per included ID in stable order. Preserve outgoing links and include each inline value once. Leave referenced artifacts as locators. A downstream renderer resolving files should read each canonical locator and revision once and apply selectors as views.
4. Reject unresolved graph targets before packing. The outside list identifies known graph nodes omitted by selection. It does not waive validation. The content pack is a derived view, separate from any workflow guidance.

## Extension boundaries

A deployment can extend kinds and verbs by supplying a revised policy and matching schema. Use domain validation for claim evidence, artifact rights, revision freshness and software acceptance. Domain-specific tests must distinguish a binding from its outcome. This specification does not require a pipeline, Git provider, relational engine or lifecycle. It provides no automatic truth scoring, data migration or authorization mechanism.
