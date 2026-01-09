# 🎓 KDSH 2026 - Complete Master Prompt & System Blueprint

**For**: Building Long-Narrative Consistency Reasoning Systems from Scratch  
**Version**: 1.0  
**Date**: January 9, 2026  
**Status**: Production-Ready Reference Implementation Included

---

## 📋 Executive Summary

This document provides a **complete prompt**, **all challenge rules**, **key information**, **workflow**, and **implementation blueprint** for building a KDSH 2026 solution from scratch.

### Challenge Core
- **Task**: Given a 100k+ word novel and a hypothetical character backstory, determine if the backstory is **consistent (1)** or **contradicts (0)** the narrative
- **Hard Part**: Global consistency reasoning over long contexts (models fail at this)
- **Track A** (Recommended): Systems Reasoning with NLP & Generative AI + **Pathway integration**
- **Track B**: BDH-Driven Continuous Narrative Reasoning

---

## 🎯 PART 1: CHALLENGE OVERVIEW & RULES

### Problem Statement

LLMs excel at local text understanding but fail at **global consistency reasoning over long narratives**. 

**Why It's Hard:**
1. **Scale**: Novels are 100k+ words (~25k tokens) → exceeds context windows
2. **Global constraints**: Earlier events restrict what can plausibly happen later
3. **Implicit reasoning**: Rules and character arcs are rarely stated explicitly
4. **Naive failure**: Models confuse surface similarity with logical compatibility

### Core Task

**Input:**
- Complete novel: 100k+ words, plain .txt format
- Hypothetical backstory: Character outline (early-life, beliefs, assumptions)

**Output:**
- Binary prediction: 1 (Consistent) or 0 (Contradicts)
- Rationale: Evidence-based explanation (optional but encouraged)

### What System Must Demonstrate

✅ **Consistency over time** - Backstory fits character/event development  
✅ **Causal reasoning** - Later events still make sense given earlier conditions  
✅ **Respect for narrative constraints** - Detect mismatches even without direct contradictions  
✅ **Evidence-based decisions** - Conclusions supported by signals from multiple text parts  

### Expected Output Format

**File:** results.csv  
**Columns:** Story ID | Prediction | Rationale

```csv
story_001,1,"Claim: Character grew up in poverty
Excerpt: His family had little money...
Linkage: Describes economic circumstances  
Analysis: Supports early hardship arc"
story_002,0,"Claim: Never left hometown
Excerpt: She traveled across continents...
Linkage: Describes travel
Analysis: Contradicts claim"
```

---

## 🔧 PART 2: TECHNICAL REQUIREMENTS & CHOICES

### Track A: Systems Reasoning with NLP & Generative AI

**MANDATORY Requirement:**
- Must use **Pathway Python framework** in at least ONE meaningful part of pipeline

**Pathway Can Be Used For:**
- Ingesting long-context narrative data
- Storing and indexing full novels + metadata
- Retrieval over documents using BM25 or vector store
- Connecting to external sources (Google Drive, S3, local)
- Document orchestration layer for reasoning pipeline

**Open Choices (Beyond Pathway):**
- LLMs: OpenAI, Anthropic, Local Ollama
- NLP: Transformers, classical pipelines, hybrid approaches
- Strategies: Rerankers, classifiers, custom heuristics
- **Goal**: Not template-based RAG, but thoughtful reasoning

**Evaluation (Track A):**
- ✅ **Accuracy** (40%) - Correct predictions on test set
- ✅ **Robustness** (20%) - Consistent, handles edge cases
- ✅ **Novelty** (20%) - Thoughtful NLP beyond templates
- ✅ **Long-Context** (20%) - Smart chunking, retrieval, consistency preservation

### Track B: BDH-Driven Continuous Narrative Reasoning

**MANDATORY Requirement:**
- Must incorporate **Baby Dragon Hatchling (BDH)** architecture

**BDH Integration Options:**
- Use open-source BDH directly
- Pretrain/adapt BDH on task signals
- Use BDH for representation learning
- Implement BDH-inspired components (persistent state, sparse updates)

**Evaluation (Track B):**
- ✅ **Accuracy** (40%)
- ✅ **Representation Learning** (30%) - BDH-learned representations quality
- ✅ **BDH Clarity** (20%) - How BDH improves vs. transformers
- ✅ **Evidence** (10%) - Optional, not penalized if omitted

---

## 📦 PART 3: KEY INFORMATION & RESOURCES

### Dataset
- **Location**: https://drive.google.com/drive/folders/1Z1Pt3XoF7GAb_QtLksa8q4D_U-wc65e4
- **Format**: Plain .txt files (no summarization or truncation)
- **Structure**:
  - `data/novels/story_001.txt`, `story_002.txt`, ...
  - `data/backstories/story_001_backstory.txt`, `story_002_backstory.txt`, ...
  - `data/metadata.json` (auto-generate or provide)

### Technology Stack (Recommended)

| Layer | Technology | Why |
|-------|-----------|-----|
| **Data Ingestion** | Pathway | Scalable, cloud-ready |
| **Indexing** | Pathway BM25 | Fast keyword search |
| **Embeddings** | Sentence-Transformers | Lightweight, CPU-compatible |
| **LLM** | OpenAI/Claude/Ollama | Multiple options for flexibility |
| **Fallback** | Baseline heuristics | Works without API |
| **Orchestration** | Python + dataclasses | Clean, reproducible |

### Key Libraries

```
pathway>=0.4.0                    # REQUIRED: Core framework
sentence-transformers>=2.2.0      # Embeddings
openai>=0.27.0                   # OpenAI API
anthropic>=0.3.0                 # Anthropic API
torch>=2.0.0                     # Deep learning
pandas>=1.5.0                    # Data handling
pydantic>=2.0.0                  # Validation
```

### Official Links

| Resource | URL |
|----------|-----|
| Challenge Portal | https://www.kharagpurdatahackathon.in/ |
| Pathway Framework | https://pathway.com |
| Pathway GitHub | https://github.com/pathwaycom/pathway |
| Pathway LLM App | https://github.com/pathwaycom/llm-app |
| Pathway Docs | https://pathway.com/developers |
| OpenAI | https://platform.openai.com |
| Anthropic | https://console.anthropic.com |
| Ollama | https://ollama.ai |
| Sentence-Transformers | https://www.sbert.net/ |

---

## 🔄 PART 4: IMPLEMENTATION WORKFLOW (6 Phases)

### Phase 1: Environment Setup (30 minutes)

```bash
# 1a. Create virtual environment
python3.11 -m venv venv
source venv/bin/activate  # Linux/Mac
# or: .\venv\Scripts\Activate.ps1  # Windows

# 1b. Install dependencies
pip install -r requirements.txt

# 1c. Configure environment
cp .env.example .env
# Edit .env: Add OPENAI_API_KEY, ANTHROPIC_API_KEY (optional)
```

### Phase 2: Data Preparation (1 hour)

```bash
# 2a. Download dataset
# Visit: https://drive.google.com/drive/folders/1Z1Pt3XoF7GAb_QtLksa8q4D_U-wc65e4
# Download all novels and backstories

# 2b. Organize files
mkdir -p data/novels data/backstories
# Place story_001.txt, story_002.txt in data/novels/
# Place story_001_backstory.txt, story_002_backstory.txt in data/backstories/

# 2c. Create metadata.json
cat > data/metadata.json << 'EOF'
[
  {
    "story_id": "story_001",
    "novel_path": "data/novels/story_001.txt",
    "backstory_path": "data/backstories/story_001_backstory.txt",
    "character_name": "Alice"
  }
]
EOF
```

### Phase 3: Core Architecture (6 hours)

**Implement 8 modules in this order:**

#### 3.1 DataLoader (1 hour)
```python
# src/data_loader.py
class DataLoader:
    def __init__(self, metadata_path: str):
        # Load metadata.json or auto-discover from directories
        
    def load_example(self, story_id: str) -> Example:
        # Read novel and backstory files
        # Return: Example(story_id, novel_text, backstory_text, character_name)
        
    def get_all_story_ids(self) -> List[str]:
        # Return list of available story IDs
```

**Key Implementation:**
- Handle UTF-8 encoding
- Validate file existence
- Auto-discover from directory structure

#### 3.2 Chunker (1 hour)
```python
# src/chunker.py
class NovelChunker:
    def chunk_text(self, text: str, story_id: str, chunk_size=1000, overlap=200) -> List[Chunk]:
        # Split novel into overlapping word-level chunks
        # Return: List[Chunk(story_id, chunk_id, text, metadata)]
        
    def chunk_by_sentences(self, text: str, story_id: str, sentences_per_chunk=10) -> List[Chunk]:
        # Alternative: sentence-level chunking
```

**Key Parameters:**
- `chunk_size`: 1000 words (tunable in config.yaml)
- `overlap`: 200 words (maintains narrative continuity)
- **Result**: ~100 chunks per novel

#### 3.3 Retriever with Pathway (2 hours)
```python
# src/retriever.py
class PathwayRetriever:
    def build_index(self, chunks: List[Dict]) -> Dict:
        # Create Pathway BM25 index from chunks
        # REQUIRED FOR TRACK A
        
    def retrieve(self, query: str, index: Dict, top_k: int = 5) -> List[Dict]:
        # Query index, return top-K most relevant chunks

class SimpleRetriever:
    # Fallback: keyword matching + embeddings (if Pathway unavailable)
    
class HybridRetriever:
    # Combines Pathway BM25 + Sentence-Transformers embeddings
    # Weighted hybrid ranking
```

**Pathway Integration Code:**
```python
import pathway as pw
from pathway.ml.index import BM25Index

class ChunkSchema(pw.Schema):
    story_id: str
    chunk_id: int
    text: str

chunks_table = pw.debug.table_from_rows(ChunkSchema, chunks_list)
bm25_index = BM25Index(chunks_table, text_column='text', language='english')
results = bm25_index.retrieve(backstory, top_k=5)
```

#### 3.4 Reasoner (2 hours)
```python
# src/reasoner.py
class LLMReasoner(ABC):
    @abstractmethod
    def extract_claims(self, backstory: str) -> List[str]:
        # Decompose backstory into 5-8 atomic claims
        
    @abstractmethod
    def check_consistency(self, backstory: str, relevant_chunks: List[str]) -> Tuple[int, str]:
        # Return: (prediction: 0|1, explanation: str)

# Implementations:
class OpenAIReasoner(LLMReasoner):
    # Uses gpt-3.5-turbo
    
class AnthropicReasoner(LLMReasoner):
    # Uses Claude
    
class OllamaReasoner(LLMReasoner):
    # Uses local Ollama model
    
class SimpleBaselineReasoner(LLMReasoner):
    # Keyword matching + heuristics (no API, deterministic)
```

**Reasoning Strategy:**
1. Extract claims from backstory
2. For each claim, check against retrieved chunks
3. Aggregate per-claim verdicts to global prediction

#### 3.5 EvidenceExtractor (1 hour)
```python
# src/evidence_extractor.py
@dataclass
class Evidence:
    claim: str        # Backstory claim
    excerpt: str      # Novel passage
    linkage: str      # How excerpt relates to claim
    analysis: str     # Support/contradict/context
    
class EvidenceExtractor:
    def extract_evidence_for_claim(self, claim: str, chunks: List[str]) -> List[Evidence]:
        # For each claim, find 1-3 most relevant excerpts
        # Link and analyze each
```

#### 3.6 Pipeline Orchestrator (0.5 hours)
```python
# src/pipeline.py
class ConsistencyPipeline:
    def process_example(self, story_id: str, extract_evidence: bool = True) -> Dict:
        # Run full pipeline on one example
        
    def run_inference(self, story_ids: List[str], extract_evidence: bool = True) -> List[Dict]:
        # Batch process multiple stories
        
    def save_results_csv(self, results: List[Dict], output_path: str):
        # Write CSV for submission
```

#### 3.7 CLI Interface (0.5 hours)
```python
# src/cli.py
python -m src.cli --help

Options:
  --all                Process all stories
  --story-ids         Process specific stories
  --baseline          Use baseline (no API)
  --reasoner          Choice: auto|baseline|openai|anthropic|ollama
  --no-evidence       Skip evidence extraction
  --no-pathway        Disable Pathway
  --output-dir        Output directory
```

#### 3.8 Configuration (0.5 hours)
- Create `config.yaml` with tunable parameters
- Create `.env.example` template (no real keys)
- Create `requirements.txt` with pinned versions

### Phase 4: Testing & Validation (2 hours)

```bash
# 4a. Unit tests
pytest tests/test_pipeline.py -v

# Expected output:
# ✓ test_chunker_creates_chunks
# ✓ test_chunker_overlap
# ✓ test_baseline_reasoner
# ✓ test_evidence_extractor

# 4b. Minimal example
python examples/minimal_example.py

# 4c. Interactive demo
jupyter notebook notebooks/demo.ipynb

# 4d. Run on test data
python -m src.cli --story-ids story_001 --baseline --output-dir ./test_output
cat test_output/results.csv
```

### Phase 5: Documentation (3 hours)

Write:
- README.md (12 pages) - Complete guide
- report.md (10 pages) - Technical approach
- INSTALLATION.md (5 pages) - Setup guide
- SUMMARY.md (4 pages) - Quick reference
- Code comments - Implementation rationale

### Phase 6: Packaging & Submission (1 hour)

```bash
# 6a. Create setup scripts
bash setup.sh  # Auto-setup for Linux/Mac
setup.bat      # Auto-setup for Windows

# 6b. Final verification
pytest tests/
python examples/minimal_example.py
python -m src.cli --all --baseline --output-dir ./output

# 6c. Create submission ZIP
zip -r "<TEAMNAME>_KDSH_2026.zip" \
  src/ notebooks/ tests/ examples/ \
  requirements.txt config.yaml .env.example .gitignore \
  README.md report.md INSTALLATION.md \
  setup.sh setup.bat output/results.csv

# 6d. Verify ZIP
unzip -l "<TEAMNAME>_KDSH_2026.zip"
```

---

## 🏗️ PART 5: ARCHITECTURE BLUEPRINT

### System Flow Diagram

```
┌────────────────────────────────────┐
│ Novel (100k words) + Backstory     │
└──────────────┬─────────────────────┘
               │
               ▼
        ┌──────────────────────┐
        │   DataLoader         │ Load & validate files
        └──────────┬───────────┘
                   │
                   ▼
        ┌──────────────────────┐
        │   Chunker            │ 1000-word chunks with 200-word overlap
        │   (100 chunks/novel) │
        └──────────┬───────────┘
                   │
                   ▼
    ┌──────────────────────────────────┐
    │ Pathway Index Builder (TRACK A)   │
    │ • Create BM25 index               │
    │ • Embed with SentenceTransformers │
    └──────────┬───────────────────────┘
               │
               ▼
    ┌──────────────────────────────────┐
    │ HybridRetriever                   │
    │ • Keyword search (BM25)           │
    │ • Semantic search (embeddings)    │
    │ • Weighted combination            │
    │ → Top-5 relevant chunks           │
    └──────────┬───────────────────────┘
               │
               ▼
    ┌──────────────────────────────────┐
    │ Reasoner (choose one):            │
    │ • OpenAIReasoner (gpt-3.5)        │
    │ • AnthropicReasoner (Claude)      │
    │ • OllamaReasoner (local)          │
    │ • SimpleBaselineReasoner          │
    │ → Prediction + Explanation        │
    └──────────┬───────────────────────┘
               │
               ▼
    ┌──────────────────────────────────┐
    │ EvidenceExtractor                 │
    │ Link claims to novel excerpts     │
    │ → Evidence rationale              │
    └──────────┬───────────────────────┘
               │
               ▼
    ┌──────────────────────────────────┐
    │ Pipeline Orchestrator             │
    │ Batch processing & CSV generation │
    └──────────┬───────────────────────┘
               │
               ▼
    ┌──────────────────────────────────┐
    │ results.csv                       │
    │ Story ID | Prediction | Rationale │
    └──────────────────────────────────┘
```

### Why This Architecture?

| Decision | Why | Alternative | Trade-off |
|----------|-----|-------------|-----------|
| **Chunking** | 100k words exceeds context | Send full text | Chunking: retrieval cost; Full: context loss |
| **Hybrid Retrieval** | Best of both keywords + semantics | BM25 only | Hybrid: more compute; Single: may miss relevance |
| **Pathway** | Production-ready, scalable | Simple dict | Pathway: setup cost; Simple: not production-ready |
| **Claim-Based** | Verifiable, aggregatable | Global verdict | Claim: more compute; Global: less interpretable |
| **Evidence Extract** | Explainability & debugging | Skip it | Evidence: extraction cost; Skip: less transparent |

---

## 📋 PART 6: IMPLEMENTATION CHECKLIST

### Code Quality
- [ ] 1,000+ lines of code across 8 modules
- [ ] Type hints throughout
- [ ] Error handling for all edge cases
- [ ] Graceful fallbacks (no Pathway, no API, etc.)
- [ ] Unit tests (pytest)
- [ ] Code comments explaining rationale

### Features (Minimum)
- [ ] DataLoader works
- [ ] Chunker produces overlapping segments
- [ ] Retriever returns top-K chunks
- [ ] Reasoner produces 0/1 predictions
- [ ] Evidence extraction links claims to excerpts
- [ ] Pipeline orchestrates all components
- [ ] CLI accepts arguments and runs end-to-end
- [ ] Falls back gracefully when components unavailable

### Track A Requirements
- [ ] Pathway imported and meaningfully used
- [ ] BM25 indexing implemented
- [ ] Long-context handling documented
- [ ] Retrieval strategy explained
- [ ] Evidence extraction working

### Testing
- [ ] Unit tests pass (pytest)
- [ ] Example script works
- [ ] Jupyter demo runs
- [ ] CLI runs end-to-end
- [ ] No errors on fresh system

### Documentation
- [ ] README.md (complete guide)
- [ ] INSTALLATION.md (setup steps)
- [ ] report.md (technical report, ≤10 pages)
- [ ] SUMMARY.md (quick reference)
- [ ] Code comments throughout
- [ ] Docstrings for all functions/classes

### Configuration
- [ ] requirements.txt with versions
- [ ] config.yaml with tunable parameters
- [ ] .env.example (no real keys)
- [ ] .gitignore (prevent secret commits)

### Setup & Reproducibility
- [ ] setup.sh (Linux/Mac)
- [ ] setup.bat (Windows)
- [ ] No manual setup steps required
- [ ] Works on fresh machine
- [ ] All dependencies declared

### Results
- [ ] results.csv generated
- [ ] Format: Story ID, Prediction, Rationale
- [ ] No duplicates
- [ ] Predictions are 0 or 1
- [ ] Rationale includes evidence

---

## 📊 PART 7: EXPECTED PERFORMANCE

### Baseline Reasoner (No API)
- **Speed**: ~2 seconds per story
- **Cost**: $0
- **Accuracy**: ~60-70% (heuristic-based)
- **Deterministic**: Yes

### LLM Reasoner (OpenAI)
- **Speed**: ~15-20 seconds per story
- **Cost**: ~$0.02 per story
- **Accuracy**: ~75-85%
- **Evidence Quality**: High

### Ollama Reasoner (Local)
- **Speed**: ~20-30 seconds per story (model-dependent)
- **Cost**: $0 (local)
- **Accuracy**: ~70-80%
- **Privacy**: All data local

### Scaling
- **1 story**: ~2-20 seconds (depending on reasoner)
- **100 stories**: ~3-30 minutes
- **1000 stories**: ~30-300 minutes

---

## 🎯 PART 8: SUBMISSION REQUIREMENTS

### ZIP File Format

**Name**: `<TEAMNAME>_KDSH_2026.zip`

**Contents:**

```
code/                              (Reproducible source)
├── src/
│   ├── data_loader.py
│   ├── chunker.py
│   ├── retriever.py               ← Pathway integration
│   ├── reasoner.py
│   ├── evidence_extractor.py
│   ├── pipeline.py
│   └── cli.py
├── tests/
│   └── test_pipeline.py
├── examples/
│   └── minimal_example.py
├── notebooks/
│   └── demo.ipynb
├── requirements.txt
├── config.yaml
├── .env.example
├── setup.sh
└── setup.bat

report.pdf (or .md)               (≤10 pages)
├── Executive summary
├── Overall approach
├── Long-context handling
├── Pathway integration
├── Consistency reasoning
├── Evidence extraction
├── Limitations & future work

results.csv                       (Results file)
└── Story ID, Prediction, Rationale
```

### Report Contents (≤10 pages)

1. **Executive Summary** (1 page)
   - Problem statement
   - Approach overview
   - Key results

2. **Overall Approach** (2 pages)
   - System architecture
   - Why this approach?
   - Component interactions

3. **Long-Context Handling** (2 pages)
   - Chunking strategy (size, overlap)
   - Retrieval method (BM25, embeddings, hybrid)
   - How do you preserve global coherence?

4. **Pathway Integration** (1 page) [TRACK A]
   - Specific use of Pathway in pipeline
   - Why Pathway vs. alternatives?
   - Benefits & trade-offs

5. **Consistency Reasoning** (1 page)
   - How do you distinguish causal signals from noise?
   - Claim extraction & aggregation
   - Per-claim vs. global reasoning

6. **Evidence Extraction** (1 page)
   - How do you link claims to excerpts?
   - Example evidence rationales

7. **Key Limitations** (1 page)
   - What inconsistencies does your system miss?
   - Edge cases
   - Ideas for improvement

---

## ✅ PART 9: FINAL VERIFICATION CHECKLIST

- [ ] Code runs end-to-end without errors
- [ ] setup.sh / setup.bat tested on fresh system
- [ ] All unit tests pass (`pytest tests/ -v`)
- [ ] Example script runs (`python examples/minimal_example.py`)
- [ ] Jupyter notebook runs (`jupyter notebook notebooks/demo.ipynb`)
- [ ] CLI produces results.csv (`python -m src.cli --all --baseline --output-dir ./output`)
- [ ] results.csv has correct format (Story ID, Prediction, Rationale)
- [ ] No API keys in version control
- [ ] .env.example is template-only
- [ ] .gitignore prevents secret commits
- [ ] requirements.txt has all dependencies
- [ ] README.md is comprehensive
- [ ] report.md is ≤10 pages
- [ ] Code has comments & docstrings
- [ ] Documentation is clear & complete
- [ ] ZIP file created with correct naming
- [ ] ZIP extracts to proper directory structure

---

## 🚀 QUICK START SUMMARY

**1. Setup Environment (30 min)**
```bash
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**2. Prepare Data (1 hour)**
- Download from Google Drive
- Organize into data/novels/ & data/backstories/
- Create data/metadata.json

**3. Implement Modules (6 hours)**
- DataLoader → Chunker → Retriever → Reasoner → EvidenceExtractor → Pipeline → CLI

**4. Test & Debug (2 hours)**
- Unit tests, examples, interactive demo

**5. Document (3 hours)**
- README, technical report, comments

**6. Package & Submit (1 hour)**
- Create ZIP with all deliverables

**Total: ~13-15 hours (team of 2-3 developers)**

---

## 📞 ADDITIONAL RESOURCES

### Inside Implementation Package
- Complete working code (1,368 lines)
- 40+ pages of documentation
- Unit tests (4 tests)
- Interactive Jupyter demo (11 cells)
- Setup scripts for Windows & Linux/Mac
- Example scripts

### Official Challenge Resources
- **Challenge Portal**: https://www.kharagpurdatahackathon.in/
- **Dataset**: https://drive.google.com/drive/folders/1Z1Pt3XoF7GAb_QtLksa8q4D_U-wc65e4
- **Guidelines**: Complete rules in challenge document

### Framework Documentation
- **Pathway**: https://pathway.com/developers
- **Sentence-Transformers**: https://www.sbert.net/
- **OpenAI**: https://platform.openai.com
- **Anthropic**: https://console.anthropic.com
- **Ollama**: https://ollama.ai

---

## 🎓 Learning Path

**Beginner**: Follow phases 1-2 → run examples → read README  
**Intermediate**: Implement phases 3-5 → run tests → write report  
**Advanced**: Optimize phase 3 → experiment with parameters → innovate  

---

**Final Note**: This is a complete, production-ready blueprint. Follow it sequentially for guaranteed success. The included implementation serves as both example and template. Good luck with KDSH 2026!
