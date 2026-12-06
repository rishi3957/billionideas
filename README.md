# BillionIdeas
50 Indian B2B workflow hypotheses in one static, interactive prototype directory.

[Open the demos](https://rishi3957.github.io/billionideas/)

Each link opens a separate browser-only app with domain-specific fields, sample records, status and review filters, editing, persistence, CSV export, evidence, an alternative, and a revenue calculator. No production workflow, payment, network integration, accounts or sensitive inputs. All records are fictional. Revenue is hypothetical gross recurring revenue, not validated demand, profit or advice. Source evidence establishes a workflow or sector, not software willingness to pay. Demos are intentionally public and not a commercial SaaS.

Build: `python3 src/build.py`. Serve for development: `python3 -m http.server 8000 --directory docs`. Deploy Github Pages from `main:/docs`. Generated output is checked in. No external assets or runtime dependencies.
