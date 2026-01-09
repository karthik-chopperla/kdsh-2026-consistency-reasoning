#!/usr/bin/env python
"""
Example: Minimal standalone script to test one example without dependencies.

Run from project root:
    python examples/minimal_example.py
"""

import sys
from pathlib import Path

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.data_loader import DataLoader
from src.chunker import NovelChunker
from src.retriever import HybridRetriever
from src.reasoner import SimpleBaselineReasoner


def main():
    """Run minimal example."""
    
    print("=" * 70)
    print("KDSH 2026 - Minimal Example")
    print("=" * 70)
    
    # Initialize components
    print("\n[1] Initializing components...")
    data_loader = DataLoader()
    chunker = NovelChunker(chunk_size=1000, overlap=200)
    retriever = HybridRetriever(use_pathway=False, use_embeddings=False)
    reasoner = SimpleBaselineReasoner()
    
    # Get available stories
    story_ids = data_loader.get_all_story_ids()
    
    if not story_ids:
        print("\n✗ No stories found!")
        print("  Make sure to:")
        print("  1. Download dataset from Google Drive")
        print("  2. Extract into data/novels/ and data/backstories/")
        print("  3. Create data/metadata.json")
        return
    
    print(f"✓ Found {len(story_ids)} stories")
    
    # Process first story
    story_id = story_ids[0]
    print(f"\n[2] Loading {story_id}...")
    example = data_loader.load_example(story_id)
    print(f"✓ Loaded: {len(example.novel_text)} chars (novel), "
          f"{len(example.backstory_text)} chars (backstory)")
    
    # Chunk
    print(f"\n[3] Chunking novel...")
    chunks = chunker.chunk_text(example.novel_text, story_id)
    print(f"✓ Created {len(chunks)} chunks")
    
    # Prepare for retriever
    from src.chunker import chunks_to_dict_list
    chunks_dict = chunks_to_dict_list(chunks)
    
    # Retrieve
    print(f"\n[4] Retrieving relevant chunks...")
    retriever.build_index(chunks_dict)
    relevant = retriever.retrieve(example.backstory_text, top_k=5)
    print(f"✓ Retrieved {len(relevant)} relevant chunks")
    
    # Reason
    print(f"\n[5] Checking consistency...")
    relevant_texts = [c['text'] for c in relevant]
    prediction, explanation = reasoner.check_consistency(
        example.backstory_text,
        relevant_texts
    )
    
    print(f"\n{'=' * 70}")
    print("RESULT")
    print(f"{'=' * 70}")
    print(f"Story ID: {story_id}")
    print(f"Prediction: {prediction} "
          f"({'Consistent' if prediction == 1 else 'Contradicts'})")
    print(f"Explanation: {explanation}")
    print(f"{'=' * 70}\n")


if __name__ == "__main__":
    main()
