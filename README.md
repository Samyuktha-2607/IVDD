# DiscDockNet

DiscDockNet is a hypothesis-generating web application based on Guner et al., Biomedicines 2026, 14, 983. It docks five nutraceutical ligands against 16 intervertebral disc degeneration targets and supports STRING protein-protein interaction analysis, GO/KEGG enrichment, MCC hub gene analysis, and consensus result presentation.

## Folder layout

```text
discdocknet/
├── .github/
│   └── copilot-instructions.md
├── backend/
│   ├── discdocknet/
│   │   ├── __init__.py
│   │   ├── api.py
│   │   ├── scoring.py
│   │   ├── network.py
│   │   ├── docking.py
│   │   ├── pipeline.py
│   │   ├── validation.py
│   │   └── data/
│   │       └── .gitkeep
│   ├── tests/
│   │   └── __init__.py
│   ├── cache/
│   │   └── .gitkeep
│   ├── requirements.txt
│   └── README.md
├── frontend/
│   └── README.md
├── .gitignore
└── README.md
```

Setup instructions: coming soon
