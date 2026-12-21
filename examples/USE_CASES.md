---
name: knowledge-examples
domain_id: dkr
product_id: core
feature_id: knowledge
status: proposed
---
# DKR / Core / Knowledge

These are independent synthetic examples. Each JSON document is a valid default-profile graph. IDs in this file identify acceptance scenarios, not a new universal naming rule.

### DKR-CORE-KNOWLEDGE-UC-001 — Catalog available information

| Field | Value |
|---|---|
| **id** | DKR-CORE-KNOWLEDGE-UC-001 |
| **actor** | Research agent |
| **trigger** | Check whether district counts are available |
| **postcondition** | A national collection can be cited without downloading all rows. An analysis can reference its selected rows and a shared embedded units table. |

Given [Atlas](atlas/knowledge.json), when the agent selects register, then population is a visible link outside the pack. When it selects estimate, only estimate, north and units are included. Moving units to a file preserves the links. A lone notebook is a valid root.

Validation — test_collection_stays_small, test_inline_and_database, test_storage_move_keeps_identity, test_catalog_handles_chain_and_isolate.

### DKR-CORE-KNOWLEDGE-UC-002 — Explain conflicting claims

| Field | Value |
|---|---|
| **id** | DKR-CORE-KNOWLEDGE-UC-002 |
| **actor** | Historian |
| **trigger** | Compare evidence about a crossing |
| **postcondition** | Both claims remain addressable. The common source appears once. Each use retains its own role and locator. |

Given [History Engine](history/knowledge.json), when the scene is packed, then the discovered photograph remains a lead and both diary citations survive.

Validation — test_multiple_views_one_source, test_discovered_not_implicitly_consumed.

### DKR-CORE-KNOWLEDGE-UC-003 — Trace a software promise

| Field | Value |
|---|---|
| **id** | DKR-CORE-KNOWLEDGE-UC-003 |
| **actor** | Reviewer |
| **trigger** | Check how a CSV limit is implemented and tested |
| **postcondition** | A reviewer can identify the requirement, implementation, validation and result independently. |

Given [software DKR](software/knowledge.json), when the requirement and result are selected, then both implementation and validation point back to the same requirement. Removing the result leaves a valid knowledge graph with no recorded outcome.

Validation — test_software_trace, test_no_implicit_outcome. Passing structural checks never certifies the example software.
