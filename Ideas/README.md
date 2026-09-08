# Ideas

Ideas are a first-class IdeaOS surface. This directory is the live corpus, not a
scratch shelf and not a governance WIP parking lot.

```text
create -> expand -> decide -> execute
```

Ingest from here. Do not hide idea packs under `WIP/` or a consumer-repo date
folder.

| Shelf | What it holds |
|-------|----------------|
| `Ideas 0/` | Earlier packs and business-plan artifacts |
| `Ideas 1/` | Named idea notes and later dossiers |
| `Ideas 2/` | Current zip packs |
| `ideas OpenClaw/` | OpenClaw / igorbot packs |

Lifecycle owners after ingest:

- expand: `modules/idea-expander`
- decide: `modules/idea-expander-decision-node`
- execute: `skills/l9-idea-execute`
- new product repository: `skills/l9-idea-foundry`

## Idea Graph boundary

This directory is canonical IdeaOS source material. It is **not** the portfolio
graph database and it does not store hand-maintained ranking files.

IdeaOS may derive a versioned `IdeaGraphProjection` from a bound idea artifact.
That projection contains source-grounded lifecycle and semantic assertions only.
Cross-idea intersections, leverage, centrality, matching, community structure,
and portfolio ranking belong to the `idea-portfolio` domain in
`Quantum-L9/Cognitive.Engine.Graphs`.

CEG-derived `IdeaGraphContextPacket` results return to IdeaOS as evidence for
expansion and decision context. They never silently rewrite the files in this
corpus.

Historical filenames are not semantic identity. A raw note or ZIP becomes graph
ready only after IdeaOS binds the source and emits a projection with source
provenance. See `architecture/07_IDEA_GRAPH_PORTFOLIO_CONTEXT.md`.
