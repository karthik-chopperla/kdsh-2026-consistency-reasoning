"""
Main orchestration pipeline.
Coordinates all components: data loading, chunking, retrieval, reasoning, evidence.
"""

import os
import json
import csv
from typing import List, Dict, Optional, Tuple
from dataclasses import asdict
import sys

from src.data_loader import DataLoader, Example
from src.chunker import NovelChunker, chunks_to_dict_list
from src.retriever import HybridRetriever
from src.reasoner import LLMReasoner, OpenAIReasoner, SimpleBaselineReasoner
from src.evidence_extractor import EvidenceExtractor, EvidenceAggregator


class ConsistencyPipeline:
    """End-to-end pipeline for consistency reasoning."""
    
    def __init__(self, 
                 data_loader: DataLoader,
                 chunker: NovelChunker,
                 retriever: HybridRetriever,
                 reasoner: LLMReasoner,
                 evidence_extractor: Optional[EvidenceExtractor] = None,
                 use_pathway: bool = True):
        """
        Initialize pipeline.
        
        Args:
            data_loader: DataLoader instance
            chunker: NovelChunker instance
            retriever: HybridRetriever instance
            reasoner: LLMReasoner instance (OpenAI, Anthropic, or Baseline)
            evidence_extractor: Optional evidence extractor
            use_pathway: Whether to use Pathway for indexing
        """
        self.data_loader = data_loader
        self.chunker = chunker
        self.retriever = retriever
        self.reasoner = reasoner
        self.evidence_extractor = evidence_extractor or EvidenceExtractor()
        self.use_pathway = use_pathway
    
    def process_example(self, story_id: str, 
                       extract_evidence: bool = True) -> Dict:
        """
        Process one example: load, chunk, retrieve, reason, extract evidence.
        
        Args:
            story_id: Story identifier
            extract_evidence: Whether to extract evidence rationale
        
        Returns:
            Dictionary with prediction, explanation, and optional evidence
        """
        try:
            # Load example
            example = self.data_loader.load_example(story_id)
            print(f"Processing {story_id}...")
            
            # Chunk novel
            chunks = self.chunker.chunk_text(example.novel_text, story_id)
            print(f"  Chunked into {len(chunks)} pieces")
            
            chunks_dict = chunks_to_dict_list(chunks)
            
            # Build retrieval index
            self.retriever.build_index(chunks_dict)
            
            # Retrieve relevant chunks
            relevant_chunks = self.retriever.retrieve(
                example.backstory_text,
                top_k=5
            )
            relevant_texts = [c['text'] for c in relevant_chunks]
            print(f"  Retrieved {len(relevant_texts)} relevant chunks")
            
            # Main consistency check
            prediction, explanation = self.reasoner.check_consistency(
                example.backstory_text,
                relevant_texts
            )
            print(f"  Prediction: {prediction} ({'Consistent' if prediction == 1 else 'Contradicts'})")
            
            # Extract evidence (optional)
            evidence_text = ""
            evidence_json = []
            if extract_evidence:
                claims = self.reasoner.extract_claims(example.backstory_text)
                print(f"  Extracted {len(claims)} claims")
                
                all_evidence = []
                for claim in claims[:3]:  # Limit to 3 claims for efficiency
                    evidence = self.evidence_extractor.extract_evidence_for_claim(
                        claim,
                        relevant_texts,
                        max_excerpts=2
                    )
                    all_evidence.extend(evidence)
                
                evidence_text = self.evidence_extractor.format_evidence_for_csv(all_evidence)
                evidence_json = self.evidence_extractor.format_evidence_for_json(all_evidence)
            
            return {
                'story_id': story_id,
                'prediction': prediction,
                'explanation': explanation,
                'rationale': evidence_text,
                'evidence_json': evidence_json,
                'success': True
            }
        
        except Exception as e:
            print(f"  ERROR: {str(e)}")
            return {
                'story_id': story_id,
                'prediction': 1,  # Default to consistent
                'explanation': f"Error processing: {str(e)}",
                'rationale': "",
                'evidence_json': [],
                'success': False,
                'error': str(e)
            }
    
    def run_inference(self, story_ids: List[str], 
                     extract_evidence: bool = True,
                     output_dir: str = "./output") -> List[Dict]:
        """
        Run inference on all stories.
        
        Args:
            story_ids: List of story IDs to process
            extract_evidence: Whether to extract evidence
            output_dir: Where to save results
        
        Returns:
            List of result dictionaries
        """
        os.makedirs(output_dir, exist_ok=True)
        
        results = []
        total = len(story_ids)
        
        for i, story_id in enumerate(story_ids, 1):
            print(f"\n[{i}/{total}] Processing {story_id}...")
            result = self.process_example(story_id, extract_evidence)
            results.append(result)
        
        return results
    
    def save_results_csv(self, results: List[Dict], output_path: str) -> None:
        """
        Save results to CSV format (submission format).
        
        Args:
            results: List of result dictionaries
            output_path: Where to save CSV file
        """
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(
                f,
                fieldnames=['Story ID', 'Prediction', 'Rationale']
            )
            writer.writeheader()
            
            for result in results:
                writer.writerow({
                    'Story ID': result['story_id'],
                    'Prediction': result['prediction'],
                    'Rationale': result['rationale']
                })
        
        print(f"\nResults saved to {output_path}")
    
    def save_results_json(self, results: List[Dict], output_path: str) -> None:
        """
        Save detailed results to JSON.
        
        Args:
            results: List of result dictionaries
            output_path: Where to save JSON file
        """
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # Convert to JSON-serializable format
        json_results = []
        for r in results:
            json_results.append({
                'story_id': r['story_id'],
                'prediction': r['prediction'],
                'explanation': r['explanation'],
                'evidence': r['evidence_json'],
                'success': r['success']
            })
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(json_results, f, indent=2)
        
        print(f"Detailed results saved to {output_path}")


def create_default_pipeline(reasoner_choice: str = "auto",
                           use_pathway: bool = True,
                           baseline: bool = False,
                           ollama_model: str = "meta-llama/Llama-2-7b") -> ConsistencyPipeline:
    """
    Create a default pipeline with standard configuration.

    Args:
        reasoner_choice: 'auto'|'baseline'|'openai'|'anthropic'|'ollama'
        use_pathway: Use Pathway for retrieval
        baseline: Force baseline reasoner (no API)
        ollama_model: Model name to use for OllamaReasoner

    Returns:
        Configured ConsistencyPipeline
    """
    # Data loader
    data_loader = DataLoader(metadata_path="./data/metadata.json")
    
    # Chunker
    chunker = NovelChunker(chunk_size=1000, overlap=200)
    
    # Retriever (with Pathway if available)
    retriever = HybridRetriever(use_pathway=use_pathway, use_embeddings=True)
    
    # Reasoner
    # Select reasoner
    reasoner = None
    if baseline or reasoner_choice == 'baseline':
        reasoner = SimpleBaselineReasoner()
    elif reasoner_choice == 'openai':
        try:
            reasoner = OpenAIReasoner()
        except Exception as e:
            print(f"Warning: OpenAI reasoner not available: {e}")
            reasoner = SimpleBaselineReasoner()
    elif reasoner_choice == 'anthropic':
        try:
            from src.reasoner import AnthropicReasoner
            reasoner = AnthropicReasoner()
        except Exception as e:
            print(f"Warning: Anthropic reasoner not available: {e}")
            reasoner = SimpleBaselineReasoner()
    elif reasoner_choice == 'ollama':
        try:
            from src.reasoner import OllamaReasoner
            reasoner = OllamaReasoner(model=ollama_model)
        except Exception as e:
            print(f"Warning: Ollama reasoner not available: {e}")
            reasoner = SimpleBaselineReasoner()
    else:
        # auto: prefer OpenAI if key present, else baseline
        try:
            reasoner = OpenAIReasoner()
        except Exception:
            reasoner = SimpleBaselineReasoner()
    
    # Evidence extractor
    evidence_extractor = EvidenceExtractor(llm_reasoner=reasoner)
    
    return ConsistencyPipeline(
        data_loader=data_loader,
        chunker=chunker,
        retriever=retriever,
        reasoner=reasoner,
        evidence_extractor=evidence_extractor,
        use_pathway=use_pathway
    )
