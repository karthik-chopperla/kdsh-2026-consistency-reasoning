"""
LLM-based consistency reasoning module.
Supports OpenAI, Anthropic, and local models.
"""

import os
from typing import List, Dict, Tuple, Optional
from abc import ABC, abstractmethod


class LLMReasoner(ABC):
    """Base class for LLM-based reasoning."""
    
    @abstractmethod
    def check_consistency(self, backstory: str, relevant_chunks: List[str]) -> Tuple[int, str]:
        """
        Check if backstory is consistent with chunks.
        
        Args:
            backstory: Backstory text
            relevant_chunks: List of relevant novel excerpts
        
        Returns:
            (prediction, explanation) where prediction is 0 or 1
        """
        pass
    
    @abstractmethod
    def extract_claims(self, backstory: str) -> List[str]:
        """
        Extract key claims from backstory.
        
        Args:
            backstory: Backstory text
        
        Returns:
            List of atomic claims
        """
        pass


class OpenAIReasoner(LLMReasoner):
    """Reasoning using OpenAI API."""
    
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-3.5-turbo",
                 temperature: float = 0.3, max_tokens: int = 300):
        """
        Initialize OpenAI reasoner.
        
        Args:
            api_key: OpenAI API key (from env if not provided)
            model: Model name
            temperature: Response randomness (0.0-1.0)
            max_tokens: Max response length
        """
        try:
            from openai import OpenAI
        except ImportError:
            raise ImportError("OpenAI package not installed. Install with: pip install openai")
        
        api_key = api_key or os.getenv('OPENAI_API_KEY')
        if not api_key:
            raise ValueError("OPENAI_API_KEY not provided or set in environment")
        
        self.client = OpenAI(api_key=api_key)
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
    
    def _call_api(self, prompt: str, max_tokens: Optional[int] = None) -> str:
        """Make API call to OpenAI."""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": "You are a careful literary analyst evaluating character consistency."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=self.temperature,
            max_tokens=max_tokens or self.max_tokens
        )
        return response.choices[0].message.content.strip()
    
    def extract_claims(self, backstory: str) -> List[str]:
        """Extract atomic claims from backstory."""
        # Truncate for API call
        backstory_excerpt = backstory[:2000]
        
        prompt = f"""Extract 5-8 key claims about character background from this backstory:

{backstory_excerpt}

Format each claim on a new line as a concise statement (one sentence).
Example:
- Character grew up in poverty
- Character is ambitious
- Character has trust issues

Claims:"""
        
        try:
            response = self._call_api(prompt, max_tokens=200)
            claims = [line.strip().lstrip('- ').strip() 
                     for line in response.split('\n') if line.strip()]
            return claims[:8]  # Limit to 8 claims
        except Exception as e:
            print(f"Warning: Could not extract claims: {e}")
            return []
    
    def check_consistency(self, backstory: str, relevant_chunks: List[str]) -> Tuple[int, str]:
        """
        Check if backstory is consistent with novel excerpts.
        
        Args:
            backstory: Backstory text
            relevant_chunks: List of relevant novel passages
        
        Returns:
            (prediction, explanation)
        """
        backstory_excerpt = backstory[:1500]
        chunks_text = "\n\n---EXCERPT---\n\n".join([c[:500] for c in relevant_chunks[:5]])
        
        prompt = f"""You are evaluating whether a character's backstory is consistent with a novel.

BACKSTORY:
{backstory_excerpt}

RELEVANT NOVEL EXCERPTS:
{chunks_text}

Question: Is the backstory CONSISTENT with the novel's narrative, or does it CONTRADICT key events, traits, or world-rules shown in the novel?

Respond with:
1. Your verdict: "CONSISTENT" or "CONTRADICT"
2. Your reasoning (2-3 sentences)

Format:
VERDICT: [CONSISTENT/CONTRADICT]
REASONING: [explanation]"""
        
        try:
            response = self._call_api(prompt, max_tokens=200)
            
            # Parse response
            verdict_line = [l for l in response.split('\n') if 'VERDICT' in l.upper()]
            if verdict_line:
                verdict = verdict_line[0].lower()
                prediction = 1 if 'consistent' in verdict else 0
            else:
                prediction = 1 if 'consistent' in response.lower() else 0
            
            return prediction, response
        
        except Exception as e:
            print(f"Warning: LLM call failed: {e}")
            return 1, f"Error: {str(e)}"  # Default to consistent on error


class AnthropicReasoner(LLMReasoner):
    """Reasoning using Anthropic Claude API."""
    
    def __init__(self, api_key: Optional[str] = None, model: str = "claude-3-sonnet-20240229",
                 temperature: float = 0.3, max_tokens: int = 300):
        """
        Initialize Anthropic reasoner.
        
        Args:
            api_key: Anthropic API key
            model: Model name
            temperature: Response randomness
            max_tokens: Max response length
        """
        try:
            import anthropic
        except ImportError:
            raise ImportError("Anthropic package not installed. Install with: pip install anthropic")
        
        api_key = api_key or os.getenv('ANTHROPIC_API_KEY')
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY not provided or set in environment")
        
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
    
    def _call_api(self, prompt: str) -> str:
        """Make API call to Anthropic."""
        message = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )
        return message.content[0].text.strip()
    
    def extract_claims(self, backstory: str) -> List[str]:
        """Extract atomic claims from backstory."""
        backstory_excerpt = backstory[:2000]
        
        prompt = f"""Extract 5-8 key claims about character background from this backstory:

{backstory_excerpt}

Format each claim on a new line as a concise statement.
Claims:"""
        
        try:
            response = self._call_api(prompt)
            claims = [line.strip().lstrip('- ').strip() 
                     for line in response.split('\n') if line.strip()]
            return claims[:8]
        except Exception as e:
            print(f"Warning: Could not extract claims: {e}")
            return []
    
    def check_consistency(self, backstory: str, relevant_chunks: List[str]) -> Tuple[int, str]:
        """Check if backstory is consistent with novel excerpts."""
        backstory_excerpt = backstory[:1500]
        chunks_text = "\n\n---EXCERPT---\n\n".join([c[:500] for c in relevant_chunks[:5]])
        
        prompt = f"""You are evaluating whether a character's backstory is consistent with a novel.

BACKSTORY:
{backstory_excerpt}

RELEVANT NOVEL EXCERPTS:
{chunks_text}

Is the backstory CONSISTENT with the novel's narrative, or does it CONTRADICT key events/traits?

VERDICT: [CONSISTENT/CONTRADICT]
REASONING: [2-3 sentences]"""
        
        try:
            response = self._call_api(prompt)
            prediction = 1 if 'consistent' in response.lower() else 0
            return prediction, response
        except Exception as e:
            print(f"Warning: LLM call failed: {e}")
            return 1, f"Error: {str(e)}"


class OllamaReasoner(LLMReasoner):
    """Reasoning using local Ollama model via the `ollama` CLI.

    This class calls the `ollama run <model> --prompt "..."` command
    and captures stdout. Ensure `ollama` is installed and the model
    is available locally (e.g., `ollama pull <model>`).
    """

    def __init__(self, model: str = "meta-llama/Llama-2-7b", temperature: float = 0.3,
                 max_tokens: int = 300):
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens

    def _call_ollama(self, prompt: str) -> str:
        import shlex
        import subprocess

        # Use stdin instead of --prompt flag
        cmd = ["ollama", "run", self.model]
        try:
            # Run the ollama command with prompt on stdin
            result = subprocess.run(cmd, input=prompt, capture_output=True, text=True, check=True)
            return result.stdout.strip()
        except FileNotFoundError:
            raise RuntimeError("`ollama` CLI not found. Install Ollama and ensure it's on PATH.")
        except subprocess.CalledProcessError as e:
            # Return stderr for diagnostics
            raise RuntimeError(f"Ollama failed: {e.stderr or e.stdout}")

    def extract_claims(self, backstory: str) -> List[str]:
        backstory_excerpt = backstory[:2000]
        prompt = (
            "Extract 5-8 key claims about character background from this backstory:\n\n"
            + backstory_excerpt
            + "\n\nFormat each claim on a new line as a concise statement. Claims:"
        )
        try:
            response = self._call_ollama(prompt)
            claims = [line.strip().lstrip('- ').strip() for line in response.split('\n') if line.strip()]
            return claims[:8]
        except Exception as e:
            print(f"Warning: Could not extract claims with Ollama: {e}")
            return []

    def check_consistency(self, backstory: str, relevant_chunks: List[str]) -> Tuple[int, str]:
        backstory_excerpt = backstory[:1500]
        chunks_text = "\n\n---EXCERPT---\n\n".join([c[:500] for c in relevant_chunks[:5]])

        prompt = (
            "You are evaluating whether a character's backstory is consistent with a novel.\n\n"
            f"BACKSTORY:\n{backstory_excerpt}\n\n"
            f"RELEVANT NOVEL EXCERPTS:\n{chunks_text}\n\n"
            "Question: Is the backstory CONSISTENT with the novel's narrative, or does it CONTRADICT key events, traits, or world-rules?\n\n"
            "Respond with:\nVERDICT: [CONSISTENT/CONTRADICT]\nREASONING: [2-3 sentences]"
        )
        try:
            response = self._call_ollama(prompt)
            prediction = 1 if 'consistent' in response.lower() else 0
            return prediction, response
        except Exception as e:
            print(f"Warning: Ollama call failed: {e}")
            return 1, f"Error: {str(e)}"

class SimpleBaselineReasoner(LLMReasoner):
    """
    Baseline reasoner using keyword heuristics (no API required).
    Useful for testing pipeline without LLM cost.
    """
    
    def __init__(self):
        """Initialize baseline reasoner."""
        self.contradiction_keywords = {
            'never', 'didnt', 'wasn\'t', 'not', 'contrary',
            'opposite', 'against', 'unlike', 'different', 'conflicting', 'contradicts'
        }
    
    def extract_claims(self, backstory: str) -> List[str]:
        """Extract claims by splitting backstory into sentences."""
        sentences = backstory.split('.')
        return [s.strip() for s in sentences if len(s.strip()) > 10][:8]
    
    def check_consistency(self, backstory: str, relevant_chunks: List[str]) -> Tuple[int, str]:
        """
        Simple heuristic: if chunks contain contradiction keywords
        related to backstory content, predict contradict.
        """
        backstory_lower = backstory.lower()
        chunks_lower = ' '.join([c.lower() for c in relevant_chunks])
        
        # Extract key entities from backstory
        backstory_entities = set(backstory_lower.split())
        chunk_entities = set(chunks_lower.split())
        
        # Check if backstory content appears in chunks
        if not (backstory_entities & chunk_entities):
            return 0, "Backstory content not found in novel."
        
        # Check for explicit contradictions
        contradiction_count = sum(
            1 for kw in self.contradiction_keywords
            if kw in chunks_lower
        )
        
        if contradiction_count > 2:
            return 0, f"Found {contradiction_count} contradiction signals in novel."
        
        return 1, "Backstory appears consistent with novel content."
