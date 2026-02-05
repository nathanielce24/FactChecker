"""Abstract base class for fact-checking pipelines."""
from abc import ABC, abstractmethod
from typing import Optional, Callable, Dict, List, Tuple


class BasePipeline(ABC):
    
    @abstractmethod
    def extract_claims(self, content: str) -> List[str]:
        pass
    
    @abstractmethod
    def query_dataset_for_similar_claims(
        self,
        claim: str,
        similarity_threshold: float = 0.85
    ) -> List[Dict]:
        pass
    
    @abstractmethod
    def generate_search_queries(self, claim: str) -> List[str]:
        pass
    
    @abstractmethod
    def fetch_source_urls(
        self,
        queries: List[str],
        num_sources: int = 20,
        tracker = None,
        claim_index: int = 0,
        total_claims: int = 1
    ) -> List[str]:
        pass
    
    @abstractmethod
    def analyze_source(
        self,
        claim: str,
        source_url: str,
        source_text: str
    ) -> Dict:
        pass
    
    @abstractmethod
    def generate_final_verdict(
        self,
        claim: str,
        evidence: str
    ) -> Dict:
        pass
    
    @abstractmethod
    def check_claim(
        self,
        claim: str,
        num_sources: int = 20,
        max_sources_to_analyze: int = 5,
        tracker = None,
        claim_index: int = 0,
        total_claims: int = 1
    ) -> Dict:
        pass
    
    def check_content(
        self,
        content: str,
        num_sources: int = 20,
        max_claims: int = 10,
        max_sources_to_analyze: int = 5,
        progress_callback: Optional[Callable[[int, str], None]] = None
    ) -> Dict[str, Dict]:
        from .progress_tracker import (
            create_progress_tracker,
            report_initialization,
            report_claim_progress,
            report_completion
        )
        
        tracker = create_progress_tracker(progress_callback)
        report_initialization(tracker)
        
        # Extract claims
        claims = self.extract_claims(content)
        if not claims:
            raise ValueError("No claims identified in text.")
        
        # Limit to max_claims
        claims = claims[:max_claims]
        
        results = {}
        total_claims = len(claims)
        
        for i, claim in enumerate(claims):
            report_claim_progress(
                tracker, i, total_claims,
                f"Processing claim {i+1} of {total_claims}..."
            )
            
            result = self.check_claim(
                claim,
                num_sources=num_sources,
                max_sources_to_analyze=max_sources_to_analyze,
                tracker=tracker,
                claim_index=i,
                total_claims=total_claims
            )
            results[claim] = result
        
        report_completion(tracker)
        return results
