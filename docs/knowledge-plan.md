# OpenDKR knowledge implementation plan

## Goal and ownership

Give an agent a consistent way to describe what exists, how it relates to other knowledge and where the authoritative content lives. A collection, a disputed claim and an application requirement should each stand alone. Keep the existing [folder routing design](domain-knowledge-repo_summary.md) responsible for selecting the allowed scope. This proposal begins after that selection.

OpenDKR owns the record and relationship contract, default policy and portable conformance tests. An installation owns its types, storage permissions, routing and stage rules. A consuming project owns discovery, retention, domain assessments and the decision to reuse a source. Existing files can be referenced in place. There is no repository migration or new mandatory workflow.

## Delivery sequence

| Step | Change | Acceptance check |
|---|---|---|
| 1. Specify | Put the default JSON shape, vocabulary and policy in dkr/knowledge. Add stable identity, revision, selector and optional inline content. | A knowledge-only instance needs no product or stage. A small dataset can move to a database without breaking incoming links. |
| 2. Validate | Check identity and ownership uniqueness, graph endpoints, allowed link basis, lineage cycles and the inline byte limit. | Invalid examples fail before any pack is emitted. Reference cycles terminate. |
| 3. Assemble | Select authorized roots, follow allowed relations and emit a stable content pack. Keep links to omitted items visible. | Shared records appear once, collection children stay outside by default and discovery alone never includes a lead. |
| 4. Exercise domains | Maintain separate Atlas, History Engine and software fixtures. Keep conditions and tests in examples/USE_CASES.md. | Each example validates independently. Competing claims retain citation context. Implementation, test binding and test result remain separable. |
| 5. Compare | Compare how two independently validated implementations use kinds, storage, relationships, metadata and content packs. | The catalog selects inputs and the historical view selects evidence. IDs stay scoped to each project and a lead stays outside the pack. |
| 6. Verify and review | Run the offline suite, check schema parity and inspect the public diff for private data. Run private compatibility checks separately. | Record test results, gaps and follow-up decisions on the PR. Keep the branch unmerged for review. |

## Adoption after review

1. Start with one routed folder or read-only adapter per project. Store the native identifier and revision, including explicit unknown revisions. Keep generated graphs outside authoritative input directories.
2. Compare coverage against native outputs. Investigate missing references, lost roles or ambiguous owners before adoption. Re-run the same cases on every policy or vocabulary change.
3. Decide whether the default follow list and 4 KiB inline budget fit each host. Confirm authorization before resolving content. Keep all external reads outside this validator.
4. Version incompatible changes. If an adapter loses fidelity, stop consuming its generated views and continue reading the native sources. No source rewrite is needed for rollback.

## Review boundary

These tests check representation and selection. They cannot establish that an assertion is true, that an external URI resolves, that a software test actually covers a promise, or that a catalog grants reuse rights. Cross-project identity decisions and automatic storage migration require separate review.
