# KDSH 2026: Long-Narrative Consistency Reasoning

A complete, production-ready solution for the Kharagpur Data Science Hackathon 2026 challenge.

**Track A**: Systems Reasoning with NLP & Generative AI

## Task

Given a long-form novel (~100k+ words) and a hypothetical backstory for one character, determine if the backstory is **consistent** (1) or **contradicts** (0) the narrative.

The system must:
- Handle long context (novels can exceed typical LLM context windows)
- Perform causal and logical reasoning
- Track narrative constraints across the entire story
- Provide evidence-based decisions

## Quick Start

### 1. Clone & Setup Environment

```bash
# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate  # Linux/Mac
# or: .\venv\Scripts\Activate.ps1  # Windows PowerShell

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.example .env
# Edit .env to add your OpenAI/Anthropic API keys (optional)
```

### 2. Download Dataset

1. Visit: https://drive.google.com/drive/folders/1Z1Pt3XoF7GAb_QtLksa8q4D_U-wc65e4
2. Download all stories and backstories
3. Organize into:
   ```
   data/
   ├── novels/
   │   ├── story_001.txt
   │   ├── story_002.txt
   │   └── ...
   ├── backstories/
   │   ├── story_001_backstory.txt
   │   ├── story_002_backstory.txt
   │   └── ...
   └── metadata.json  (auto-generated or provided)
   ```

### 3. Create Metadata (Auto-Discovery)

The system auto-discovers metadata from the directory structure. To create manually:

```python
import json
from pathlib import Path

metadata = []
novels_dir = Path("data/novels")
backstories_dir = Path("data/backstories")

for novel_file in sorted(novels_dir.glob("*.txt")):
    story_id = novel_file.stem
    backstory_file = backstories_dir / f"{story_id}_backstory.txt"
    
    if backstory_file.exists():
        metadata.append({
            "story_id": story_id,
            "novel_path": str(novel_file),
            "backstory_path": str(backstory_file),
            "character_name": "Unknown"
        })

with open("data/metadata.json", 'w') as f:
    json.dump(metadata, f)
```

### 4. Run Inference

**Option A: Process all stories (with LLM reasoning)**

```bash
python -m src.cli --all --output-dir ./output
```

**Option B: Process specific stories**

```bash
python -m src.cli --story-ids story_001 story_002 story_003 --output-dir ./output
```

**Option C: Baseline reasoning (no API cost, no LLM API key required)**

```bash
python -m src.cli --all --baseline --output-dir ./output
```

**Option D: Skip evidence extraction (faster)**

```bash
python -m src.cli --all --no-evidence --output-dir ./output
```

### 5. Review Results

Check `output/results.csv` with columns:
- **Story ID**: story identifier
- **Prediction**: 0 (Contradicts) or 1 (Consistent)
- **Rationale**: Evidence-based explanation (optional)

## Architecture

### Components

```
src/
├── data_loader.py      # Load novels & backstories from disk
├── chunker.py          # Split long texts into overlapping chunks
├── retriever.py        # Pathway-based hybrid retrieval (BM25 + embeddings)
├── reasoner.py         # LLM-based consistency checking
├── evidence_extractor.py # Extract supporting evidence
├── pipeline.py         # End-to-end orchestration
└── cli.py             # Command-line interface
```

### Data Flow

```
Novel + Backstory
       ↓
   [Chunker]         → Split into 1000-word overlapping chunks
       ↓
[HybridRetriever]    → Find top-5 relevant chunks using:
       ↓              - Keyword matching (BM25 via Pathway)
  [Reasoner]         → LLM checks consistency against chunks
       ↓              - Claim extraction
       ↓              - Evidence aggregation
[EvidenceExtractor]  → Link excerpts to backstory claims
       ↓
  [Pipeline]         → Generate CSV output
```

### Key Design Decisions

#### 1. **Long-Context Handling**

Problems with naive approaches:
- Can't fit 100k words into LLM context windows (usually 4k-200k tokens)
- Loses global coherence if chunking carelessly
- Wastes computation on irrelevant passages

Our solution:
- **Semantic Chunking**: Split into ~1000-word chunks with 200-word overlap
- **Hybrid Retrieval**: Combine keyword matching (BM25) + semantic similarity
- **Pathway Integration**: Use Pathway for efficient indexing and retrieval

```python
# Retrieve only most relevant chunks for reasoning
retriever = HybridRetriever(use_pathway=True)
relevant_chunks = retriever.retrieve(backstory, top_k=5)
# Now reason over ~5000 words instead of 100k
```

#### 2. **Consistency Checking**

Two strategies:

**A. LLM-based (Recommended)**
```python
reasoner = OpenAIReasoner()
prediction, explanation = reasoner.check_consistency(
    backstory,
    relevant_chunks  # Pre-filtered by retriever
)
```

**B. Baseline Heuristic (No API cost)**
```python
reasoner = SimpleBaselineReasoner()
# Uses keyword matching, entity overlap, contradiction detection
```

#### 3. **Evidence Rationale**

For each backstory claim, extract:
- Relevant novel excerpts (verbatim, ~300 chars)
- Linkage to the claim
- Analysis (supports/contradicts/constrains)

```python
evidence = evidence_extractor.extract_evidence_for_claim(
    claim="Character grew up in poverty",
    relevant_chunks=[...],
    max_excerpts=2
)
```

#### 4. **Pathway Integration**

We use Pathway for:

```python
# 1. Data ingestion (reading from Google Drive, local files)
# Already loaded via data_loader.py

# 2. Document indexing (storing and querying chunks)
retriever = HybridRetriever(use_pathway=True)  # Uses Pathway BM25 internally

# 3. Retrieval orchestration (ranking and filtering)
# Pathway's ml.index module provides efficient BM25 search
```

Example:
```python
# Pathway automatically handles distributed indexing if needed
chunks_table = pw.debug.table_from_rows(ChunkSchema, chunks_list)
bm25_index = pw.ml.index.BM25Index(chunks_table, text_column='text')
results = bm25_index.retrieve(query, top_k=5)
```

## Configuration

Edit `config.yaml` to customize:

```yaml
chunking:
  strategy: "word-level"  # or "sentence-level"
  chunk_size: 1000
  overlap: 200

retrieval:
  method: "hybrid"  # bm25, semantic, or hybrid
  top_k: 5
  threshold: 0.3

reasoning:
  model: "openai"  # or "anthropic"
  model_name: "gpt-3.5-turbo"
  temperature: 0.3

evidence:
  extract: true
  max_excerpts_per_claim: 3
```

## Example Usage

### In Python Code

```python
from src.pipeline import create_default_pipeline

# Create pipeline with OpenAI LLM
pipeline = create_default_pipeline(use_openai=True, use_pathway=True)

# Process one story
result = pipeline.process_example("story_001", extract_evidence=True)
print(f"Prediction: {result['prediction']}")
print(f"Evidence: {result['rationale']}")

# Batch process
story_ids = ["story_001", "story_002", "story_003"]
results = pipeline.run_inference(story_ids, extract_evidence=True)

# Save CSV
pipeline.save_results_csv(results, "./output/results.csv")
```

### In Jupyter Notebook

See `notebooks/demo.ipynb` for full walkthrough:

```bash
jupyter notebook notebooks/demo.ipynb
```

The notebook covers:
- Data loading and exploration
- Chunking strategies
- Retrieval performance
- Consistency checking
- Evidence extraction
- Batch inference
- Results visualization

## Evaluation & Reproducibility

### Running on Fresh Machine

```bash
# 1. Clone repo
git clone <your-repo>
cd kdsh_2026_team

# 2. Setup environment (same as Quick Start)
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 3. Download dataset and place in data/

# 4. Create .env with API keys (optional)
cp .env.example .env
# Edit .env if using LLM

# 5. Run inference
python -m src.cli --all --output-dir ./output

# 6. Check results
cat output/results.csv
```

### Reproducibility Guarantees

- **Deterministic chunking**: Always produces same chunks for same input
- **Deterministic retrieval**: Same backstory always retrieves same top-k chunks
- **Deterministic LLM**: temperature=0.3 for low randomness
- **Fixed seeds**: Set in config for any stochastic components

To ensure exact reproducibility:
```python
import numpy as np
np.random.seed(42)
```

## Limitations & Failure Cases

### Known Limitations

1. **Implicit vs. Explicit Contradictions**
   - LLM handles explicitly stated contradictions well
   - Implicit contradictions (world-rules, tone) may be missed
   - Mitigation: Extract key traits and check consistency

2. **Long Context**: While we handle ~100k words, very implicit causal chains across 500+ pages may be missed
   - Mitigation: Use claims extraction to focus on key points

3. **API Costs**: Using OpenAI can be expensive for large datasets
   - Solution: Use baseline reasoner for testing, LLM for final submission

4. **Ambiguous Backstories**: Some backstories may be intentionally ambiguous
   - Mitigation: Flag low-confidence predictions in evidence

### Handling Failures

**If inference fails on a story:**
- Check data/ directory exists with valid .txt files
- Verify metadata.json is correctly formatted
- Check API key is valid (if using LLM)
- Try baseline reasoner for debugging

**If results seem wrong:**
- Check evidence extraction output
- Manually review relevant retrieved chunks
- Examine LLM explanation in detailed output

## File Structure

```
kdsh_2026_team/
├── src/
│   ├── __init__.py
│   ├── data_loader.py         # DataLoader class
│   ├── chunker.py             # NovelChunker class
│   ├── retriever.py           # HybridRetriever class
│   ├── reasoner.py            # LLM reasoner classes
│   ├── evidence_extractor.py  # EvidenceExtractor class
│   ├── pipeline.py            # ConsistencyPipeline orchestrator
│   └── cli.py                 # Command-line interface
│
├── data/
│   ├── novels/                # Downloaded .txt files
│   ├── backstories/           # Downloaded backstory .txt files
│   └── metadata.json          # Story metadata (auto-generated)
│
├── notebooks/
│   └── demo.ipynb             # Full Jupyter walkthrough
│
├── output/
│   ├── results.csv            # MAIN SUBMISSION FILE
│   └── results_detailed.json  # Detailed results with evidence
│
├── requirements.txt           # Python dependencies
├── config.yaml               # Configuration file
├── .env.example              # Environment template
├── README.md                 # This file
└── report.md                 # Analysis report
```

## Submission Checklist

Before submitting `TEAMNAME_KDSH_2026.zip`:

- [ ] `output/results.csv` has columns: Story ID, Prediction (0/1), Rationale
- [ ] All code runs without manual intervention
- [ ] `.env` with API keys is gitignored (use `.env.example` as template)
- [ ] `README.md` explains setup and usage
- [ ] `report.md` (≤10 pages) covers:
  - [ ] Overall approach
  - [ ] Long-context strategy (chunking, retrieval)
  - [ ] Consistency reasoning strategy
  - [ ] Evidence extraction method
  - [ ] Pathway integration details
  - [ ] Key limitations and failure cases
  - [ ] Evaluation results (if applicable)
- [ ] All dependencies in `requirements.txt`
- [ ] No large binary files (datasets, models)
- [ ] Code is clean and well-commented

## Performance Notes

### Computational Requirements

- **CPU**: Baseline reasoning works on CPU
- **GPU**: Optional for embedding models (sentence-transformers)
- **Memory**: ~2GB for loading one novel + processing
- **API Calls**: OpenAI API costs ~$0.01-0.05 per story (gpt-3.5-turbo)

### Time Estimates

- **Per story (baseline)**: ~2-5 seconds
- **Per story (with LLM)**: ~10-30 seconds
- **1000 stories (baseline)**: ~30-60 minutes
- **1000 stories (with LLM)**: ~3-8 hours

### Optimization Tips

1. **Disable evidence extraction**: `--no-evidence` (saves ~30%)
2. **Reduce retrieval top-k**: Change in config.yaml (saves ~10%)
3. **Use baseline reasoner**: No API latency (saves ~90%)
4. **Batch processing**: Process multiple stories in parallel (not yet implemented)

## Troubleshooting

### Issue: "No module named 'pathway'"
**Solution**: Install Pathway: `pip install pathway`

### Issue: "OPENAI_API_KEY not found"
**Solution**: Either:
1. Set env var: `export OPENAI_API_KEY=sk-...`
2. Or add to `.env` file
3. Or use `--baseline` flag to skip LLM

### Issue: "ModuleNotFoundError: No module named 'src'"
**Solution**: Run from project root: `cd kdsh_2026_team && python -m src.cli ...`

### Issue: "No stories found in metadata"
**Solution**: Check `data/metadata.json` exists or auto-generate it with provided script

## Contributing & Extending

### Add Custom Reasoner

```python
from src.reasoner import LLMReasoner

class CustomReasoner(LLMReasoner):
    def check_consistency(self, backstory, chunks):
        # Your logic here
        return prediction, explanation
    
    def extract_claims(self, backstory):
        # Extract claims your way
        return claims

# Use in pipeline
pipeline.reasoner = CustomReasoner()
```

### Add Custom Retriever

```python
from src.retriever import HybridRetriever

class CustomRetriever(HybridRetriever):
    def retrieve(self, backstory, top_k=5):
        # Your retrieval logic
        return chunks
```

## References

- **Official Challenge**: KDSH 2026 by IIT Kharagpur
- **Dataset**: https://drive.google.com/drive/folders/1Z1Pt3XoF7GAb_QtLksa8q4D_U-wc65e4
- **Pathway**: https://github.com/pathwaycom/pathway
- **LangChain**: https://github.com/hwchase17/langchain

## License

Team submission for KDSH 2026. Use freely for hackathon purposes.

## Questions?

Contact your mentor or check the demo notebook for examples.

---

**Good luck with the hackathon!** 🚀
