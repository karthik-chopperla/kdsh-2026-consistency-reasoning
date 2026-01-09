"""
Text chunking for long documents.
Implements word-level and sentence-level chunking with overlap.
"""

from typing import List, Dict
import re
from dataclasses import dataclass


@dataclass
class Chunk:
    """Represents one chunk of text."""
    story_id: str
    chunk_id: int
    text: str
    start_word: int
    end_word: int
    metadata: Dict = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class NovelChunker:
    """Split long texts into overlapping chunks."""
    
    def __init__(self, chunk_size: int = 1000, overlap: int = 200):
        """
        Initialize chunker.
        
        Args:
            chunk_size: Target chunk size in words
            overlap: Number of overlapping words between chunks
        """
        self.chunk_size = chunk_size
        self.overlap = overlap
    
    def chunk_text(self, text: str, story_id: str) -> List[Chunk]:
        """
        Split text into overlapping word-level chunks.
        
        Args:
            text: Full text to chunk
            story_id: Story identifier for metadata
        
        Returns:
            List of Chunk objects
        """
        words = text.split()
        chunks = []
        
        for i in range(0, len(words), self.chunk_size - self.overlap):
            chunk_words = words[i:i + self.chunk_size]
            chunk_text = ' '.join(chunk_words)
            
            chunk = Chunk(
                story_id=story_id,
                chunk_id=len(chunks),
                text=chunk_text,
                start_word=i,
                end_word=i + len(chunk_words),
                metadata={
                    'word_count': len(chunk_words),
                    'char_count': len(chunk_text)
                }
            )
            chunks.append(chunk)
        
        return chunks
    
    def chunk_by_sentences(self, text: str, story_id: str,
                          sentences_per_chunk: int = 10) -> List[Chunk]:
        """
        Alternative: split by sentences then group.
        
        Args:
            text: Full text to chunk
            story_id: Story identifier
            sentences_per_chunk: Number of sentences per chunk
        
        Returns:
            List of Chunk objects
        """
        # Simple sentence split (handles . ! ?)
        sentences = re.split(r'(?<=[.!?])\s+', text)
        chunks = []
        
        for i in range(0, len(sentences), sentences_per_chunk):
            group = sentences[i:i + sentences_per_chunk]
            chunk_text = ' '.join(group)
            
            chunk = Chunk(
                story_id=story_id,
                chunk_id=len(chunks),
                text=chunk_text,
                start_word=-1,  # Not tracked for sentence-level
                end_word=-1,
                metadata={
                    'sentence_count': len(group),
                    'char_count': len(chunk_text)
                }
            )
            chunks.append(chunk)
        
        return chunks


def chunks_to_dict_list(chunks: List[Chunk]) -> List[Dict]:
    """Convert Chunk objects to dictionaries (for Pathway)."""
    return [
        {
            'story_id': c.story_id,
            'chunk_id': c.chunk_id,
            'text': c.text,
            'start_word': c.start_word,
            'end_word': c.end_word,
            **c.metadata
        }
        for c in chunks
    ]
