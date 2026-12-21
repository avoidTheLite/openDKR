# How Atlas and History Engine use OpenDKR

**Design question.** Which decisions can the two implementations share, and which belong in a project adapter?

Both use the [knowledge specification](../dkr/knowledge/policy.knowledge.md) for identity, storage references, relationships and pack selection. Each project chooses what a record means and which task starts a traversal. The two examples are synthetic, independent views. They require no shared identifiers, source URLs or application dependencies.

| Decision | [Atlas catalog](atlas/knowledge.json) | [History Engine evidence](history/knowledge.json) |
|---|---|---|
| User task | Find inputs behind a district estimate | Inspect competing accounts of a river crossing |
| Record boundaries | Provider, collection, dataset, selected rows, analysis, embedded unit table and a standalone notebook | Event, assertions, journal and a possible photograph |
| Stable identity | The selected rows have their own ID and a selector into the parent database | A claim has its own ID and can change status while preserving its citations |
| What belongs on a link? | Membership through contains and analytical lineage through derivedFrom | Which claim cites which source, its role, use and page locator |
| What belongs on a record? | The owner, title and location of the data | The claim and its current status. The fixture stores status inline. An adapter may project it into metadata when the claim lives elsewhere. |
| Storage | Database references for the large resource, a repository reference for the analysis, inline units | Inline assertions and external source references |
| What is left out? | The rest of the collection and unrelated items | The unreviewed image stays outside, with its discovery link visible |
| Project-specific check | Is coverage adequate and is retention permitted? | Does this passage support the claim in the specified context? |

## Reproduce both decisions

Run from the repository root with Python 3.10 or newer.

```sh
python3 -m dkr.knowledge.compare examples/atlas/knowledge.json examples/history/knowledge.json --left-root estimate --right-root scene
```

The report counts record kinds, storage methods, relationship types, relationship bases and metadata keys independently for each document. A selected root adds its content pack membership and outgoing links. Counts describe the supplied view. They do not measure project quality or full application coverage.

**Atlas.** The estimate selects three of seven records. The district selector identifies the input, and the embedded table defines its units. Selecting register instead includes only the collection and lists population as outside. An agent can discover a dataset without reading all its rows.

**History Engine.** The scene selects four of five records. Both claims cite one journal, once as a primary account and once as secondary editorial commentary. The pack keeps both roles, one journal and a visible contradiction. Selecting a claim alone need not include the surrounding event.

## Adapter rules

1. Preserve native IDs and revisions. A physical document and its separately cited components can each have a record. Point each component at the same canonical document.
2. Decide link meaning before mapping. In particular, an informational cross-link mapped to references will expand a pack by default. Use a narrower installation policy when such expansion is undesirable.
3. Keep evidence status distinct from structural validity. A valid pack can contain conflicting claims or a dataset with unknown rights.
4. Validate the projects separately. Compare how the same rules behave for the task. Never infer a shared identity from equal local IDs.

The [tests](../tests/test_compare.py) check the two selections, isolated ID scopes, independent validation and source roles. The [software example](software/knowledge.json) provides a separate regression case for requirement and validation links.

## When a smaller pack loses information

A policy following only derivedFrom and requires keeps the district data selection but omits its units. Applied to the two historical claims, it omits their journal. The links remain visible in outside. Use the smaller selection for inspecting lineage. Use the default for interpreting values or reviewing evidence. Before narrowing a policy, test for the specific inputs the task requires.
