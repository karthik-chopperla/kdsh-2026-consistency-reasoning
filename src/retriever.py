"""
Text retrieval using Pathway and semantic similarity.
Hybrid approach: BM25 + embeddings for finding relevant chunks.
"""

import os
import json
from typing import List, Dict, Tuple
import numpy as np
from pathlib import Path

try:
    import pathway as pw
    PATHWAY_AVAILABLE = True
except ImportError:
    PATHWAY_AVAILABLE = False

try:
    from sentence_transformers import SentenceTransformer
    EMBEDDINGS_AVAILABLE = True
except ImportError:
    EMBEDDINGS_AVAILABLE = False


class SimpleRetriever:
    """
    Fallback retriever when Pathway not available.
    Uses keyword overlap + optional embeddings.
    """
    
    def __init__(self, use_embeddings: bool = True):
        """
        Initialize retriever.
        
        Args:
            use_embeddings: Whether to use semantic embeddings
        """
        self.use_embeddings = use_embeddings
        self.embedding_model = None
        
        if use_embeddings and EMBEDDINGS_AVAILABLE:
            try:
                self.embedding_model = SentenceTransformer(
                    'all-MiniLM-L6-v2',
                    device='cpu'
                )
            except Exception as e:
                print(f"Warning: Could not load embedding model: {e}")
                self.use_embeddings = False
    
    def extract_keywords(self, text: str, top_n: int = 20) -> List[str]:
        """Extract important keywords from text."""
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to',
            'for', 'of', 'with', 'by', 'from', 'is', 'are', 'was', 'were',
            'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did',
            'will', 'would', 'could', 'should', 'may', 'might', 'must', 'can'
        }
        
        words = text.lower().split()
        keywords = [
            w for w in words
            if w not in stop_words and len(w) > 3 and w.isalpha()
        ]
        
        # Return most frequent keywords
        from collections import Counter
        freq = Counter(keywords)
        return [w for w, _ in freq.most_common(top_n)]
    
    def score_by_keywords(self, backstory: str, chunks: List[Dict]) -> List[Tuple[float, int]]:
        """Score chunks by keyword overlap with backstory."""
        backstory_keywords = set(self.extract_keywords(backstory))
        
        scored = []
        for chunk in chunks:
            chunk_keywords = set(self.extract_keywords(chunk['text']))
            overlap = len(backstory_keywords & chunk_keywords)
            scored.append((overlap, chunk['chunk_id']))
        
        return sorted(scored, reverse=True)
    
    def score_by_embeddings(self, backstory: str, chunks: List[Dict]) -> List[Tuple[float, int]]:
        """Score chunks by semantic similarity using embeddings."""
        if not self.embedding_model:
            return []
        
        backstory_embedding = self.embedding_model.encode(backstory[:500], convert_to_numpy=True)
        
        scored = []
        for chunk in chunks:
            chunk_embedding = self.embedding_model.encode(chunk['text'][:500], convert_to_numpy=True)
            similarity = float(np.dot(backstory_embedding, chunk_embedding) / 
                             (np.linalg.norm(backstory_embedding) * np.linalg.norm(chunk_embedding) + 1e-8))
            scored.append((similarity, chunk['chunk_id']))
        
        return sorted(scored, reverse=True)
    
    def retrieve(self, backstory: str, chunks: List[Dict], top_k: int = 5) -> List[Dict]:
        """
        Retrieve top-k relevant chunks.
        
        Args:
            backstory: Backstory text to search for
            chunks: List of chunk dictionaries
            top_k: Number of chunks to return
        
        Returns:
            List of top-k relevant chunks
        """
        # Keyword scoring
        keyword_scores = self.score_by_keywords(backstory, chunks)
        keyword_ids = {cid: score for score, cid in keyword_scores[:top_k]}
        
        # Embedding scoring (if available)
        embedding_ids = {}
        if self.use_embeddings:
            embedding_scores = self.score_by_embeddings(backstory, chunks)
            embedding_ids = {cid: score for score, cid in embedding_scores[:top_k]}
        
        # Combine scores
        combined = {}
        for chunk in chunks:
            cid = chunk['chunk_id']
            combined[cid] = (
                keyword_ids.get(cid, 0) +
                embedding_ids.get(cid, 0) * 10  # Weight embeddings more
            )
        
        # Get top-k
        top_ids = sorted(combined.items(), key=lambda x: x[1], reverse=True)[:top_k]
        top_chunk_ids = {cid for cid, _ in top_ids}
        
        return [c for c in chunks if c['chunk_id'] in top_chunk_ids]


class PathwayRetriever:
    """
    Pathway-based retriever for indexed chunks.
    Provides BM25 and vector-based retrieval.
    """
    
    def __init__(self):
        """Initialize Pathway retriever."""
        if not PATHWAY_AVAILABLE:
            raise ImportError("Pathway not installed. Install with: pip install pathway")
    
    def build_index(self, chunks: List[Dict]) -> Dict:
        """
        Build Pathway index over chunks.
        
        Args:
            chunks: List of chunk dictionaries
        
        Returns:
            Dictionary with table and index references
        """
        try:
            # Create schema for chunks
            class ChunkSchema(pw.Schema):
                story_id: str
                chunk_id: int
                text: str
                word_count: int = 0
            
            # Convert to Pathway table
            chunks_table = pw.debug.table_from_rows(
                ChunkSchema,
                [
                    {
                        'story_id': c['story_id'],
                        'chunk_id': c['chunk_id'],
                        'text': c['text'],
                        'word_count': c.get('word_count', 0)
                    }
                    for c in chunks
                ]
            )
            
            # Build BM25 index
            bm25_index = pw.ml.index.BM25Index(
                chunks_table,
                text_column='text',
                language='english'
            )
            
            return {
                'table': chunks_table,
                'bm25_index': bm25_index,
                'chunks': chunks
            }
        
        except Exception as e:
            print(f"Warning: Could not build Pathway index: {e}")
            return None
    
    def retrieve(self, query: str, index: Dict, top_k: int = 5) -> List[Dict]:
        """
        Retrieve chunks using Pathway.
        
        Args:
            query: Query text (backstory)
            index: Index dictionary from build_index
            top_k: Number of results
        
        Returns:
            List of top-k relevant chunks
        """
        if index is None:
            return []
        
        try:
            results = index['bm25_index'].retrieve(query, top_k=top_k)
            # Convert results back to dict format
            chunk_dict = {c['chunk_id']: c for c in index['chunks']}
            return [chunk_dict[rid] for rid in results if rid in chunk_dict]
        except Exception as e:
            print(f"Warning: Pathway retrieval failed: {e}")
            return []


class HybridRetriever:
    """
    Hybrid retriever combining SimpleRetriever + PathwayRetriever.
    Falls back gracefully if Pathway unavailable.
    """
    
    def __init__(self, use_pathway: bool = True, use_embeddings: bool = True):
        """
        Initialize hybrid retriever.
        
        Args:
            use_pathway: Try to use Pathway if available
            use_embeddings: Use sentence embeddings for similarity
        """
        self.simple_retriever = SimpleRetriever(use_embeddings=use_embeddings)
        self.pathway_retriever = None
        self.pathway_index = None
        
        if use_pathway and PATHWAY_AVAILABLE:
            try:
                self.pathway_retriever = PathwayRetriever()
            except Exception as e:
                print(f"Info: Pathway not available, using simple retriever: {e}")
    
    def build_index(self, chunks: List[Dict]) -> None:
        """Build indexes (Pathway if available, or just store chunks)."""
        if self.pathway_retriever:
            self.pathway_index = self.pathway_retriever.build_index(chunks)
        self.chunks = chunks
    
    def retrieve(self, backstory: str, top_k: int = 5) -> List[Dict]:
        """
        Retrieve relevant chunks.
        
        Args:
            backstory: Backstory text
            top_k: Number of chunks to return
        
        Returns:
            List of relevant chunks
        """
        if self.pathway_retriever and self.pathway_index:
            return self.pathway_retriever.retrieve(backstory, self.pathway_index, top_k)
        else:
            return self.simple_retriever.retrieve(backstory, self.chunks, top_k)
