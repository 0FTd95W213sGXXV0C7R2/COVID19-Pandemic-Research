# Integrated audit runner
Recorded JST: 2026/11/30 17:10:56

Initial scope: four offline audits, not all 27 domains. Run workflow research-integrated manually or open notebooks/research_runner.ipynb in Colab with an existing authenticated checkout. Install openpyxl 3.1.5. CLI: python scripts/research_orchestrator.py. Use --force to rerun. Inspect state and logs. Actions uses read-only repository permissions and uploads results for seven days; it does not commit outputs. Review redistribution rights before permanent storage. Cache persists only when state and outputs are retained. No automatic retries or dependency scheduling yet. No analytical acceptance or statistical analysis. Execution testing pending.
