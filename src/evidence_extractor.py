"""
Evidence extraction and formatting.
Automatically selects relevant novel excerpts and explains their relevance.
"""

from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass, asdict


@dataclass
class Evidence:
    """One piece of evidence linking backstory to novel."""
    claim: str
    excerpt: str
    linkage: str
    analysis: str


class EvidenceExtractor:
    """Extract and format evidence for consistency decisions."""
    
    def __init__(self, llm_reasoner=None):
        """
        Initialize evidence extractor.
        
        Args:
            llm_reasoner: Optional LLM reasoner for intelligent extraction
        """
        self.llm = llm_reasoner
    
    def extract_evidence_for_claim(self, claim: str, relevant_chunks: List[str],
                                   max_excerpts: int = 3) -> List[Evidence]:
        """
        Extract evidence supporting or refuting a single claim.
        
        Args:
            claim: A specific claim from the backstory
            relevant_chunks: List of novel passages
            max_excerpts: Max number of excerpts per claim
        
        Returns:
            List of Evidence objects
        """
        evidence_list = []
        
        for chunk in relevant_chunks[:max_excerpts]:
            # Find relevant excerpt within chunk (first ~300 chars)
            excerpt = chunk[:300].strip()
            if not excerpt:
                continue
            
            # Determine linkage
            linkage = self._find_linkage(claim, excerpt)
            
            # Generate analysis
            analysis = self._analyze_relevance(claim, excerpt)
            
            evidence = Evidence(
                claim=claim,
                excerpt=excerpt,
                linkage=linkage,
                analysis=analysis
            )
            evidence_list.append(evidence)
        
        return evidence_list
    
    def _find_linkage(self, claim: str, excerpt: str) -> str:
        """Find how excerpt is relevant to claim."""
        claim_words = set(claim.lower().split())
        excerpt_words = set(excerpt.lower().split())
        
        overlap = claim_words & excerpt_words
        
        if len(overlap) > 3:
            shared = ', '.join(list(overlap)[:3])
            return f"Shares keywords: {shared}"
        elif 'character' in claim.lower() or 'protagonist' in claim.lower():
            return "Describes character traits and behavior"
        else:
            return "Describes relevant narrative event"
    
    def _analyze_relevance(self, claim: str, excerpt: str) -> str:
        """Analyze whether excerpt supports or contradicts claim."""
        claim_lower = claim.lower()
        excerpt_lower = excerpt.lower()
        
        # Look for direct support
        support_phrases = ['show', 'demonstrat', 'reveal', 'confirm', 'establish']
        if any(p in excerpt_lower for p in support_phrases):
            return "This excerpt supports the claim by directly confirming the stated trait/event."
        
        # Look for contradictions
        contradiction_phrases = ['never', 'opposite', 'contrary', 'unlike', 'contradict']
        if any(p in excerpt_lower for p in contradiction_phrases):
            return "This excerpt may contradict the claim by presenting opposing information."
        
        # Default
        if any(word in excerpt_lower for word in claim_lower.split() if len(word) > 4):
            return "This excerpt provides context related to the claim."
        
        return "This excerpt is contextually relevant to evaluating the claim."
    
    def format_evidence_for_csv(self, evidence_list: List[Evidence]) -> str:
        """
        Format evidence for CSV rationale column.
        
        Args:
            evidence_list: List of Evidence objects
        
        Returns:
            Formatted string for CSV
        """
        if not evidence_list:
            return ""
        
        formatted = []
        for e in evidence_list:
            # Escape quotes and newlines
            excerpt = e.excerpt.replace('"', "'").replace('\n', ' ')
            analysis = e.analysis.replace('"', "'").replace('\n', ' ')
            
            formatted.append(
                f"Claim: {e.claim}\n"
                f"Excerpt: {excerpt}\n"
                f"Link: {e.linkage}\n"
                f"Analysis: {analysis}"
            )
        
        return "\n---\n".join(formatted)
    
    def format_evidence_for_json(self, evidence_list: List[Evidence]) -> List[Dict]:
        """Format evidence as JSON-serializable list."""
        return [asdict(e) for e in evidence_list]


class EvidenceAggregator:
    """Aggregate evidence across multiple claims to determine overall verdict."""
    
    @staticmethod
    def aggregate_claim_verdicts(claim_verdicts: Dict[str, int]) -> int:
        """
        Aggregate individual claim verdicts into overall decision.
        
        Args:
            claim_verdicts: Dict mapping claim -> 0 (contradict) or 1 (consistent)
        
        Returns:
            Overall prediction: 0 or 1
        """
        if not claim_verdicts:
            return 1  # Default to consistent if no claims
        
        verdicts = list(claim_verdicts.values())
        contradiction_count = sum(1 for v in verdicts if v == 0)
        
        # If any claim is contradicted, overall is contradict
        if contradiction_count > 0:
            return 0
        
        return 1
    
    @staticmethod
    def explain_verdict(claim_verdicts: Dict[str, int], overall: int) -> str:
        """
        Generate explanation for the verdict.
        
        Args:
            claim_verdicts: Dict of claim verdicts
            overall: Overall prediction
        
        Returns:
            Explanation string
        """
        if not claim_verdicts:
            return "No claims to evaluate; defaulting to consistent."
        
        contradiction_claims = [c for c, v in claim_verdicts.items() if v == 0]
        consistent_claims = [c for c, v in claim_verdicts.items() if v == 1]
        
        if overall == 0:
            return (f"The backstory CONTRADICTS the novel. "
                   f"Found {len(contradiction_claims)} contradictory claims: "
                   f"{', '.join(contradiction_claims[:2])}...")
        else:
            return (f"The backstory is CONSISTENT with the novel. "
                   f"All {len(consistent_claims)} key claims are supported by or compatible with "
                   f"the narrative.")
