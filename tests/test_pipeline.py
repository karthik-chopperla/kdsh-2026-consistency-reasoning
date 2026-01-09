"""
Simple unit tests for pipeline components.
Run with: pytest tests/
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.chunker import NovelChunker
from src.reasoner import SimpleBaselineReasoner
from src.evidence_extractor import EvidenceExtractor


def test_chunker_creates_chunks():
    """Test that chunker produces valid chunks."""
    chunker = NovelChunker(chunk_size=100, overlap=20)
    text = "word " * 500  # 500 words
    
    chunks = chunker.chunk_text(text, "test_story")
    
    assert len(chunks) > 0, "Chunker should create at least one chunk"
    assert chunks[0].story_id == "test_story"
    assert chunks[0].text is not None
    assert chunks[0].chunk_id == 0


def test_chunker_overlap():
    """Test that chunks have overlap."""
    chunker = NovelChunker(chunk_size=100, overlap=20)
    text = "word " * 300
    
    chunks = chunker.chunk_text(text, "test")
    
    if len(chunks) > 1:
        # Check overlap between consecutive chunks
        chunk1_words = chunks[0].text.split()
        chunk2_words = chunks[1].text.split()
        
        # Some words should be repeated (overlap)
        overlap = len(set(chunk1_words) & set(chunk2_words))
        assert overlap > 0, "Chunks should have overlap"


def test_baseline_reasoner():
    """Test baseline reasoner produces valid output."""
    reasoner = SimpleBaselineReasoner()
    
    backstory = "The character grew up in the mountains."
    chunks = ["He spent his childhood in the valleys."]
    
    prediction, explanation = reasoner.check_consistency(backstory, chunks)
    
    assert prediction in (0, 1), "Prediction should be 0 or 1"
    assert isinstance(explanation, str), "Explanation should be string"
    assert len(explanation) > 0, "Explanation should not be empty"


def test_evidence_extractor():
    """Test evidence extraction."""
    extractor = EvidenceExtractor()
    
    claim = "Character is ambitious"
    chunks = [
        "He worked hard to achieve his dreams.",
        "She was always lazy and unmotivated.",
        "The character pursued every opportunity."
    ]
    
    evidence = extractor.extract_evidence_for_claim(claim, chunks, max_excerpts=2)
    
    assert len(evidence) <= 2, "Should return at most 2 excerpts"
    for e in evidence:
        assert e.claim is not None
        assert e.excerpt is not None
        assert e.analysis is not None


if __name__ == "__main__":
    print("Running tests...")
    
    test_chunker_creates_chunks()
    print("✓ test_chunker_creates_chunks passed")
    
    test_chunker_overlap()
    print("✓ test_chunker_overlap passed")
    
    test_baseline_reasoner()
    print("✓ test_baseline_reasoner passed")
    
    test_evidence_extractor()
    print("✓ test_evidence_extractor passed")
    
    print("\n✓ All tests passed!")
