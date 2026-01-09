# Output directory for KDSH 2026 results

Results will be saved here in CSV and JSON formats:

- `results.csv` - Main submission file (Story ID, Prediction, Rationale)
- `results_detailed.json` - Full results with evidence details

Created by running:
```bash
python -m src.cli --all --output-dir ./output
```
