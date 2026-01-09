# KDSH 2026: Master Prompt & Implementation Guidelines

**Complete Reference for Building a Long-Narrative Consistency Reasoning System**

---

## 📋 Table of Contents

1. [Challenge Overview](#challenge-overview)
2. [Task Definition](#task-definition)
3. [Technical Requirements](#technical-requirements)
4. [Implementation Workflow](#implementation-workflow)
5. [Evaluation Criteria](#evaluation-criteria)
6. [Deliverables Checklist](#deliverables-checklist)
7. [Architecture Blueprint](#architecture-blueprint)
8. [Key Resources & Links](#key-resources--links)

---

## Challenge Overview

### Problem Statement

Large language models struggle with **global consistency reasoning over long narratives**. They excel at local text understanding (summarization, QA) but fail at tracking how events, states, and constraints accumulate across a 100k+ word narrative.

### The Core Challenge

**Given:**
- A complete long-form novel (100k+ words)
- A hypothetical backstory for one central character (not part of the novel, deliberately plausible)

**Task:**
- Determine if the proposed backstory is **consistent (1)** or **contradicts (0)** the narrative

### Why It's Hard

1. **Scale**: 100k+ words (~25k+ tokens) exceeds most LLM context windows
2. **Global constraints**: Earlier events restrict what can plausibly happen later
3. **Implicit reasoning**: World-rules and character arcs are rarely stated explicitly
4. **Surface-level failure**: Models confuse correlation with causation, narrative similarity with logical compatibility

### Expected Demonstration

Your system must show:
- ✅ **Consistency over time** - Backstory fits with character/event development
- ✅ **Causal reasoning** - Later events still make sense given earlier conditions
- ✅ **Respect for narrative constraints** - Detect mismatches even without direct contradictions
- ✅ **Evidence-based decisions** - Conclusions supported by signals from multiple text parts

---

## Task Definition

### Input Format

```
1. Narrative (Complete Novel)
   - Full text: ~100k+ words
   - Format: Plain .txt
   - No summaries or truncation
   - Source: Shared Google Drive

2. Hypothetical Backstory
   - Character outline describing:
     * Early-life events
     * Formative experiences
     * Beliefs, fears, ambitions
     * Assumptions about world and rules
   - Intentionally underspecified AND overly confident in places
```

### Output Format

**CSV File (results.csv)** with columns:

| Story ID | Prediction | Rationale |
|----------|------------|-----------|
| story_001 | 1 | Earlier economic shock makes outcome necessary... |
| story_002 | 0 | Proposed backstory contradicts later actions... |
| ... | ... | ... |

**Fields:**
- **Story ID**: Text identifier (e.g., story_001)
- **Prediction**: Binary (0 = Contradict, 1 = Consistent)
- **Rationale**: Evidence-based explanation (optional but encouraged)

### Evidence Rationale Structure (Optional)

If including detailed evidence:

```
For Each Backstory Claim:
  1. Extract verbatim passages from novel (direct textual evidence)
  2. Establish explicit linkage to specific backstory claim
  3. Provide analysis of constraint/refutation/context

Example:
  Claim: "Character grew up in poverty"
  Excerpt: "His family had little money, lived in a cramped apartment..."
  Linkage: Describes economic circumstances matching claim
  Analysis: This supports early hardship narrative arc
```

---

## Technical Requirements

### Track A: Systems Reasoning with NLP & Generative AI (Recommended)

**Mandatory Requirement:**
- Must use **Pathway's Python framework** in at least ONE meaningful part of the pipeline

**Pathway can be used for:**
- Ingesting and managing long-context narrative data
- Storing and indexing full novels + metadata
- Retrieval over long documents using vector store
- Connecting to external data sources (Google Drive, local folders, S3)
- Serving as document store or orchestration layer

**Open Choices (Beyond Pathway):**
- Transformer-based LLMs (OpenAI, Anthropic, local Ollama)
- Classical NLP pipelines
- Hybrid symbolic-neural approaches
- Rerankers, classifiers, custom heuristics

**Evaluation Dimensions (Track A):**
1. ✅ Accuracy and robustness on core classification task
2. ✅ Novelty: Thoughtful use of NLP/GenAI beyond template-based pipelines
3. ✅ Long-context handling: Chunking, retrieval, memory, consistency preservation

### Track B: BDH-Driven Continuous Narrative Reasoning

**Mandatory Requirement:**
- Must incorporate **Baby Dragon Hatchling (BDH)** in one of these ways:
  * Use open-source BDH architecture directly
  * Pretrain/adapt BDH on task-relevant signals
  * Use BDH to produce representations fed into classification head
  * Implement BDH-inspired components (persistent state, sparse updates, incremental belief formation)

**Evaluation Dimensions (Track B):**
1. ✅ Accuracy and robustness on classification
2. ✅ Pretraining and representation learning with BDH
3. ✅ Clarity on how BDH mechanisms influence decisions vs. transformers
4. ✅ Evidence rationale: Optional (not required)

---

## Implementation Workflow

### Phase 1: Environment Setup

```bash
# Step 1: Create virtual environment
python3.11 -m venv venv
source venv/bin/activate  # Linux/Mac
# or: .\venv\Scripts\Activate.ps1  # Windows

# Step 2: Install dependencies
pip install -r requirements.txt

# Step 3: Configure environment
cp .env.example .env
# Edit .env with API keys (OPENAI_API_KEY, ANTHROPIC_API_KEY)
```

**Key Dependencies:**
```
pathway>=0.4.0           # Core framework (REQUIRED for Track A)
torch>=2.0.0             # Deep learning
sentence-transformers    # Embeddings (lightweight: MiniLM)
openai>=0.27.0           # OpenAI API
anthropic>=0.3.0         # Anthropic Claude API
pandas>=1.5.0            # Data handling
pydantic>=2.0.0          # Data validation
python-dotenv>=0.20.0    # Environment variables
```

### Phase 2: Data Preparation

```bash
# Step 1: Download dataset
# Visit: https://drive.google.com/drive/folders/1Z1Pt3XoF7GAb_QtLksa8q4D_U-wc65e4
# Download all novels and backstories

# Step 2: Organize files
data/
├── novels/
│   ├── story_001.txt
│   ├── story_002.txt
│   └── ...
├── backstories/
│   ├── story_001_backstory.txt
│   ├── story_002_backstory.txt
│   └── ...
└── metadata.json (auto-generated or provided)

# Step 3: Create metadata
# Auto-discovery OR manual JSON:
[
  {
    "story_id": "story_001",
    "novel_path": "data/novels/story_001.txt",
    "backstory_path": "data/backstories/story_001_backstory.txt",
    "character_name": "Alice"
  }
]
```

### Phase 3: Architecture Design

#### High-Level Pipeline

```
Novel (100k words) + Backstory
         ↓
    [DataLoader]
    Load & validate
         ↓
    [Chunker]
    Split into 1000-word overlapping segments
    (~100 chunks per novel)
         ↓
    [Pathway Index Builder]
    Create BM25 index + embeddings
         ↓
    [HybridRetriever]
    Keyword + semantic search
    Retrieve top-5 relevant chunks
         ↓
    [Reasoner]
    LLM or baseline consistency check
    Extract claims, verify against chunks
         ↓
    [EvidenceExtractor]
    Link backstory claims to novel excerpts
    Generate rationale
         ↓
    [Pipeline Orchestrator]
    Batch process all stories
    Generate CSV output
```

### Phase 4: Core Component Implementation

#### 1. DataLoader Module
**Purpose:** Load novels and backstories from disk

```python
class DataLoader:
    def __init__(self, metadata_path: str):
        # Load or auto-discover metadata
        
    def load_example(self, story_id: str) -> Example:
        # Returns: Example(story_id, novel_text, backstory_text, character_name)
        
    def get_all_story_ids(self) -> List[str]:
        # List all available story IDs
```

**Key Considerations:**
- Handle encoding issues (UTF-8)
- Validate file existence
- Support auto-discovery from directory structure

#### 2. Chunker Module
**Purpose:** Split 100k+ word novel into manageable overlapping segments

```python
class NovelChunker:
    def chunk_text(self, text: str, story_id: str) -> List[Chunk]:
        # Split into 1000-word chunks with 200-word overlap
        # Return: List[Chunk] with metadata
        
    def chunk_by_sentences(self, text: str, story_id: str) -> List[Chunk]:
        # Alternative: sentence-level chunking
```

**Key Parameters:**
- `chunk_size`: 1000 words (tunable)
- `overlap`: 200 words (maintains narrative continuity)
- **Rationale:** 100k words → ~100 manageable chunks

#### 3. Retriever Module (Pathway Integration)
**Purpose:** Find relevant novel passages for backstory evaluation

```python
class PathwayRetriever:
    def build_index(self, chunks: List[Dict]) -> Dict:
        # Create Pathway BM25 index
        # Required for Track A
        
    def retrieve(self, backstory: str, top_k: int = 5) -> List[Dict]:
        # Return top-K most relevant chunks

class HybridRetriever:
    # Combines:
    # 1. Keyword matching (Pathway BM25)
    # 2. Semantic similarity (sentence-transformers embeddings)
    # 3. Weighted hybrid ranking
```

**Pathway Integration Example:**

```python
import pathway as pw
from pathway.ml.index import BM25Index

class ChunkSchema(pw.Schema):
    story_id: str
    chunk_id: int
    text: str

# Create index
chunks_table = pw.debug.table_from_rows(ChunkSchema, chunks_list)
bm25_index = BM25Index(
    chunks_table,
    text_column='text',
    language='english'
)

# Query at inference time
results = bm25_index.retrieve(backstory, top_k=5)
```

#### 4. Reasoner Module
**Purpose:** Check consistency using LLM or heuristics

```python
class LLMReasoner(ABC):
    @abstractmethod
    def extract_claims(self, backstory: str) -> List[str]:
        # Decompose backstory into atomic claims
        
    @abstractmethod
    def check_consistency(self, backstory: str, relevant_chunks: List[str]) -> Tuple[int, str]:
        # Return: (prediction: 0|1, explanation: str)

# Implementations:
class OpenAIReasoner(LLMReasoner):
    # Uses gpt-3.5-turbo API
    
class AnthropicReasoner(LLMReasoner):
    # Uses Claude API
    
class OllamaReasoner(LLMReasoner):
    # Uses local Ollama model (no API cost)
    
class SimpleBaselineReasoner(LLMReasoner):
    # Keyword matching + heuristics (no API, deterministic)
```

**Reasoning Strategy:**
1. Extract 5-8 key claims from backstory
2. For each claim, check against retrieved chunks
3. Per-claim verdict: Support (1), Contradict (0), Neutral (?)
4. Aggregate to overall prediction

#### 5. EvidenceExtractor Module
**Purpose:** Link backstory claims to novel excerpts with explanations

```python
class EvidenceExtractor:
    def extract_evidence_for_claim(self, claim: str, chunks: List[str]) -> List[Evidence]:
        # Return: List[Evidence(claim, excerpt, linkage, analysis)]
        
@dataclass
class Evidence:
    claim: str              # The backstory claim
    excerpt: str            # Verbatim novel passage
    linkage: str            # How excerpt relates to claim
    analysis: str           # Support/contradict/context analysis
```

**Evidence Structure:**
```
For each claim:
  1. Find most relevant 1-3 novel excerpts
  2. Establish explicit linkage (why this excerpt matters)
  3. Analyze: Does it support, contradict, or provide context?
```

#### 6. Pipeline Orchestrator
**Purpose:** Coordinate all components for end-to-end processing

```python
class ConsistencyPipeline:
    def process_example(self, story_id: str, extract_evidence: bool = True) -> Dict:
        # Run full pipeline on one example
        # Return: {"story_id", "prediction", "rationale", "success", ...}
        
    def run_inference(self, story_ids: List[str], extract_evidence: bool = True) -> List[Dict]:
        # Batch process multiple stories
        
    def save_results_csv(self, results: List[Dict], output_path: str):
        # Write CSV for submission
        
    def save_results_json(self, results: List[Dict], output_path: str):
        # Write detailed JSON with all intermediate results
```

### Phase 5: CLI & Batch Processing

```bash
# Process all stories
python -m src.cli --all --output-dir ./output

# Process specific stories
python -m src.cli --story-ids story_001 story_002 story_003 --output-dir ./output

# Use baseline (no API cost)
python -m src.cli --all --baseline --output-dir ./output

# Use specific reasoner
python -m src.cli --all --reasoner ollama --ollama-model "mistral" --output-dir ./output

# Skip evidence extraction (faster)
python -m src.cli --all --no-evidence --output-dir ./output
```

### Phase 6: Evaluation & Validation

```bash
# Run unit tests
pytest tests/test_pipeline.py -v

# Run example script
python examples/minimal_example.py

# Run Jupyter demo
jupyter notebook notebooks/demo.ipynb

# Check output
cat output/results.csv
head -20 output/results_detailed.json
```

---

## Evaluation Criteria

### Track A (NLP & GenAI) - Scoring Dimensions

| Dimension | Weight | What We're Looking For |
|-----------|--------|----------------------|
| **Accuracy** | 40% | Correct predictions on test set |
| **Robustness** | 20% | Consistent performance across examples; handles edge cases |
| **Novelty** | 20% | Thoughtful NLP techniques beyond basic RAG; custom scoring, refinement strategies |
| **Long-Context Handling** | 20% | Smart chunking, retrieval, memory, global consistency preservation |

### Track B (BDH-Driven) - Scoring Dimensions

| Dimension | Weight | What We're Looking For |
|-----------|--------|----------------------|
| **Accuracy** | 40% | Correct predictions on test set |
| **Representation Learning** | 30% | Quality of BDH-learned representations; interpretability |
| **BDH Integration Clarity** | 20% | Clear explanation of how BDH mechanisms improve reasoning vs. transformers |
| **Evidence Rationale** | 10% | Optional; not penalized if omitted |

### General Evaluation Philosophy

✅ **Favored:**
- Thoughtful design and clear reasoning
- Honest discussion of limitations and failure modes
- Evidence-grounded decisions
- Reproducible results

❌ **Disfavored:**
- Template-based / off-the-shelf pipelines (Track A)
- Inconsistencies between submitted predictions and system outputs
- Lack of long-context handling strategy
- No evidence or rationale provided

---

## Deliverables Checklist

### Submission Format

**ZIP filename:** `<TEAMNAME>_KDSH_2026.zip`

**Contents:**

```
<TEAMNAME>_KDSH_2026/
│
├── code/                              [REPRODUCIBLE SOURCE CODE]
│   ├── src/
│   │   ├── data_loader.py
│   │   ├── chunker.py
│   │   ├── retriever.py
│   │   ├── reasoner.py
│   │   ├── evidence_extractor.py
│   │   ├── pipeline.py
│   │   └── cli.py
│   ├── notebooks/
│   │   └── demo.ipynb
│   ├── tests/
│   │   └── test_pipeline.py
│   ├── requirements.txt
│   ├── .env.example
│   ├── config.yaml
│   ├── setup.sh / setup.bat
│   └── README.md
│
├── report.pdf                         [TECHNICAL REPORT ≤10 PAGES]
│   (describe approach, long-context handling, causal reasoning, limitations)
│
└── results.csv                        [PREDICTION OUTPUT]
    (Story ID, Prediction, Rationale)
```

### Report Requirements (≤10 pages, excluding appendix)

**Must cover:**

1. **Overall Approach**
   - High-level system architecture
   - Why this approach for narrative consistency?

2. **Long-Context Handling**
   - Chunking strategy (size, overlap, alternatives considered)
   - Retrieval method (BM25, embeddings, hybrid)
   - How do you preserve global coherence?

3. **Consistency Reasoning**
   - How do you distinguish causal signals from noise?
   - Claim extraction and aggregation strategy
   - Per-claim vs. global reasoning

4. **Causal Reasoning**
   - How does your system detect constraint violations?
   - Examples of causal chains you can track

5. **Pathway Integration (Track A)**
   - Specific use of Pathway in your pipeline
   - Why Pathway vs. alternatives?

6. **Evidence Extraction (Track A)**
   - How do you link claims to excerpts?
   - Example evidence rationales

7. **Key Limitations & Failure Modes**
   - What types of inconsistencies does your system miss?
   - Edge cases or challenging examples
   - Ideas for future improvement

**Tone:** Clarity > Length. Be honest about limitations.

### Results CSV Format

```
Story ID,Prediction,Rationale
story_001,1,"Character's early poverty background is consistent with the work ethic demonstrated throughout the narrative. The novel establishes..."
story_002,0,"The backstory claims the character never left their hometown, but the novel explicitly describes overseas travel in Chapter 7..."
story_003,1,"Proposed backstory of scientific curiosity aligns with character's analytical decisions when solving the central mystery..."
```

**Requirements:**
- One row per test example
- No duplicates
- Rationale should be evidence-based (multi-part support preferred)

### Code Reproducibility

**Your submission must:**
- ✅ Run end-to-end in a clean environment (no manual steps)
- ✅ Read provided inputs (novel + backstory)
- ✅ Generate predictions without user intervention
- ✅ Match reported outputs exactly (or be disqualified)
- ✅ Include all dependencies in `requirements.txt`
- ✅ Have clear setup instructions (setup.sh / setup.bat)

---

## Architecture Blueprint

### Reference Implementation Flow

```
┌─────────────────────────────────────┐
│ Novel (100k words) + Backstory      │
└──────────────┬──────────────────────┘
               │
               ▼
        ┌──────────────┐
        │  DataLoader  │ Load & validate
        └──────┬───────┘
               │
               ▼
        ┌──────────────┐
        │   Chunker    │ 1000-word overlapping chunks
        └──────┬───────┘
               │
               ▼
    ┌──────────────────────────┐
    │  Pathway Index Builder    │ BM25 + embeddings index (REQUIRED Track A)
    └──────┬───────────────────┘
           │
           ▼
    ┌──────────────────────────┐
    │  HybridRetriever         │ Keyword + semantic search
    │  (Top-5 relevant chunks) │
    └──────┬───────────────────┘
           │
           ▼
    ┌──────────────────────────┐
    │  Reasoner (Choose One)   │
    │  • OpenAI LLM            │
    │  • Anthropic Claude      │
    │  • Ollama (local)        │
    │  • Baseline (heuristic)  │
    └──────┬───────────────────┘
           │
           ▼
    ┌──────────────────────────┐
    │  EvidenceExtractor       │ Link claims to excerpts
    │  (Optional but encouraged)│
    └──────┬───────────────────┘
           │
           ▼
    ┌──────────────────────────┐
    │  Pipeline Orchestrator   │ Batch & CSV generation
    └──────┬───────────────────┘
           │
           ▼
    ┌──────────────────────────┐
    │ results.csv              │ Story ID, Prediction, Rationale
    └──────────────────────────┘
```

### Key Design Decisions

**Why Chunking + Retrieval?**
- ❌ Naive: Pass 100k words to LLM → hits context limits, loses reasoning
- ✅ Smart: Chunk → retrieve curated context → fits in context window

**Why Hybrid Retrieval?**
- ❌ BM25 only: Misses semantic relevance
- ❌ Embeddings only: Slow, may rank irrelevant results
- ✅ Hybrid: Keywords + semantics = best of both worlds

**Why Claim-Based Reasoning?**
- ❌ Global: "Is backstory consistent?" → hard to debug, aggregate
- ✅ Local: "Is EACH CLAIM consistent?" → fine-grained, interpretable

**Why Pathway?**
- ❌ Simple indexing: Doesn't scale, no updates, not production-ready
- ✅ Pathway: Scales to 1000s of documents, handles updates, cloud-ready, auditable

---

## Key Resources & Links

### Official Challenge Resources

| Resource | URL | Purpose |
|----------|-----|---------|
| **Challenge Portal** | [KDSH 2026](https://www.kharagpurdatahackathon.in/) | Main challenge page |
| **Dataset** | [Google Drive Link](https://drive.google.com/drive/folders/1Z1Pt3XoF7GAb_QtLksa8q4D_U-wc65e4) | Novels & backstories (100k+ words) |
| **Track A Requirements** | Challenge guidelines | Systems Reasoning with NLP & GenAI |
| **Track B Requirements** | Challenge guidelines | BDH-Driven Continuous Reasoning |

### Pathway Framework

| Resource | URL | Purpose |
|----------|-----|---------|
| **Official Site** | [https://pathway.com](https://pathway.com) | Main Pathway portal |
| **GitHub (Core)** | [github.com/pathwaycom/pathway](https://github.com/pathwaycom/pathway) | Core Python framework |
| **GitHub (LLM App)** | [github.com/pathwaycom/llm-app](https://github.com/pathwaycom/llm-app) | LLM integration templates |
| **Documentation** | [pathway.com/developers](https://pathway.com/developers) | Complete API docs |
| **Troubleshooting** | [pathway.com/troubleshooting](https://pathway.com/troubleshooting) | Common issues |
| **Vector Store Docs** | Pathway docs | Vector DB integration |
| **Connectors** | Pathway docs | Google Drive, S3, local files |

### LLM & Embedding APIs

| Resource | URL | Purpose |
|----------|-----|---------|
| **OpenAI** | [https://platform.openai.com](https://platform.openai.com) | GPT-3.5, GPT-4 |
| **Anthropic** | [https://console.anthropic.com](https://console.anthropic.com) | Claude API |
| **Ollama** | [https://ollama.ai](https://ollama.ai) | Local LLMs (free) |
| **Sentence Transformers** | [sbert.net](https://www.sbert.net/) | Lightweight embeddings |

### Baby Dragon Hatchling (BDH) - Track B Only

| Resource | URL | Purpose |
|----------|-----|---------|
| **Official Page** | BDH project site | Main repository & model |
| **Paper (HTML)** | Full paper: HTML version | Architecture & training details |
| **GitHub** | github.com/pathwaycom/bdh | Open-source implementation |
| **HuggingFace Wrapper** | HF model hub | AutoModel compatible |
| **Educational Fork** | adamskrodzki/bdh | Visualization & learning-friendly |
| **MLX Port** | Apple Silicon optimized | For Mac users |
| **Rust Port** | High-performance variant | Production deployment |

### Python Libraries & Tools

```
# Core dependencies
pathway>=0.4.0
torch>=2.0.0
transformers>=4.30.0
sentence-transformers>=2.2.0

# LLM APIs
openai>=0.27.0
anthropic>=0.3.0

# Data & utilities
pandas>=1.5.0
pydantic>=2.0.0
python-dotenv>=0.20.0
numpy>=1.23.0

# Testing
pytest>=7.0.0

# Jupyter (optional)
jupyter>=1.0.0
notebook>=6.5.0
```

---

## Quick Start Command Reference

### Setup
```bash
python3.11 -m venv venv
source venv/bin/activate  # Linux/Mac
pip install -r requirements.txt
cp .env.example .env
```

### Run Inference
```bash
# All stories with default LLM
python -m src.cli --all --output-dir ./output

# Baseline only (no API cost)
python -m src.cli --all --baseline --output-dir ./output

# Specific reasoner
python -m src.cli --all --reasoner ollama --ollama-model "mistral" --output-dir ./output

# Skip evidence (faster)
python -m src.cli --all --no-evidence --output-dir ./output
```

### Validate
```bash
pytest tests/test_pipeline.py -v
python examples/minimal_example.py
jupyter notebook notebooks/demo.ipynb
cat output/results.csv
```

---

## Summary

This master prompt encapsulates all requirements for building a production-grade long-narrative consistency reasoning system for KDSH 2026. Follow the workflow phases sequentially, implement each module as specified, integrate Pathway as your core indexing engine (Track A), and produce a comprehensive report demonstrating your reasoning approach.

**Key Takeaway:** The challenge is not text generation—it's **structured classification over long contexts requiring careful evidence aggregation, constraint tracking, and causal reasoning.**

---

**Last Updated**: January 9, 2026  
**Status**: Complete & Ready for Implementation  
**Track Recommended**: Track A (NLP & GenAI with Pathway)  
**Estimated Implementation Time**: 40-60 hours (team of 2-3)
