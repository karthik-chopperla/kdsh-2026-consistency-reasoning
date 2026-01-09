"""
Data loader for KDSH 2026 challenge.
Handles reading novels and backstories from disk.
"""

import os
import json
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass


@dataclass
class Example:
    """Represents one example: novel + backstory."""
    story_id: str
    novel_text: str
    backstory_text: str
    character_name: Optional[str] = None
    metadata: Optional[Dict] = None


class DataLoader:
    """Load novels and backstories from disk."""
    
    def __init__(self, metadata_path: str = "./data/metadata.json"):
        """
        Initialize loader with metadata file.
        
        Args:
            metadata_path: Path to metadata JSON file containing story mappings.
                          If file doesn't exist, auto-discover from directory.
        """
        self.metadata_path = metadata_path
        self.metadata = self._load_or_discover_metadata()
    
    def _load_or_discover_metadata(self) -> List[Dict]:
        """Load metadata from file or auto-discover from directories."""
        if os.path.exists(self.metadata_path):
            with open(self.metadata_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        
        # Auto-discover: look for matching novel + backstory pairs
        novels_dir = Path("./data/novels")
        backstories_dir = Path("./data/backstories")
        
        if not novels_dir.exists():
            print(f"Warning: {novels_dir} not found. No data will be loaded.")
            return []
        
        metadata = []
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
        
        return metadata
    
    def load_example(self, story_id: str) -> Example:
        """
        Load one novel + backstory example.
        
        Args:
            story_id: The story identifier (e.g., "story_001")
        
        Returns:
            Example with novel_text and backstory_text
        
        Raises:
            ValueError: If story_id not found in metadata
        """
        entry = next(
            (m for m in self.metadata if m['story_id'] == story_id),
            None
        )
        
        if entry is None:
            raise ValueError(f"Story {story_id} not found in metadata. "
                           f"Available: {self.get_all_story_ids()}")
        
        with open(entry['novel_path'], 'r', encoding='utf-8') as f:
            novel_text = f.read()
        
        with open(entry['backstory_path'], 'r', encoding='utf-8') as f:
            backstory_text = f.read()
        
        return Example(
            story_id=story_id,
            novel_text=novel_text,
            backstory_text=backstory_text,
            character_name=entry.get('character_name', 'Unknown'),
            metadata=entry
        )
    
    def get_all_story_ids(self) -> List[str]:
        """Get list of all available story IDs."""
        return [m['story_id'] for m in self.metadata]
    
    def __len__(self) -> int:
        """Return number of available stories."""
        return len(self.metadata)
    
    def __iter__(self):
        """Iterate over all story IDs."""
        return iter(self.get_all_story_ids())
