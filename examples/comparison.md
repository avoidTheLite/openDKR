# Atlas and History Engine together

**Question.** Can a catalog help a researcher reuse material while preserving disagreements about what it shows?

Run from the repository root with Python 3.10 or newer. Both inputs are fictional and self-contained.

```sh
python3 -m dkr.knowledge.compare examples/atlas/knowledge.json examples/history/knowledge.json
```

| Question | Atlas | History Engine |
|---|---|---|
| What is the unit of work? | Locate available resources at any scale | Evaluate a claim in the context of a source |
| What does the example contain? | 8 records and 6 links, including a standalone notebook and a small embedded table | 5 records and 6 links, including competing claims and a candidate image |
| What do they share? | A catalog item called journal | The same locator recorded as diary |
| What stays local? | Collection membership and analytical lineage | Claim verdicts, source roles and page locators |

The result has one shared locator and one matching revision and selector pair. Atlas lists the journal as an archive holding. The History Engine cites a trip entry on page 4 as primary evidence and editorial commentary in the appendix as secondary evidence. The supported crossing and disputed closure remain distinct. A search agent can offer a single retrieval candidate while the historian can inspect both uses.

The comparison validates each document independently. It groups identical ref strings and returns the records and direct incoming links on each side. Inline data and similar titles do not create matches. Different selectors, different revisions or an explicit unversioned revision cannot produce a matching coordinate. Two installations can use different registries for the same logical database name. Confirm registry scope and revision semantics before reuse. The report never joins the graphs, downloads the content, assigns reliability or equates overlapping sources with independent corroboration.

For a focused view of the two claims, run the content pack example in [the quick start](../KNOWLEDGE.md). To rerun the comparison checks use `python3 -m unittest discover -s tests -p test_compare.py`.
