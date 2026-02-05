"""MiniCheck client for fact-checking claims against documents."""
import os
from typing import Optional, Tuple, List
from dotenv import load_dotenv

load_dotenv()


class MiniCheckClient:
    
    def __init__(
        self,
        model_name: str = 'flan-t5-large',
        cache_dir: str = './ckpts',
        enable_prefix_caching: bool = False
    ):
        self.model_name = model_name
        self.cache_dir = cache_dir
        self.enable_prefix_caching = enable_prefix_caching
        self._scorer = None
    
    def _get_scorer(self):
       
        if self._scorer is None:
            from minicheck.minicheck import MiniCheck
            
            if self.model_name == 'Bespoke-MiniCheck-7B':
                self._scorer = MiniCheck(
                    model_name=self.model_name,
                    enable_prefix_caching=self.enable_prefix_caching,
                    cache_dir=self.cache_dir
                )
            else:
                self._scorer = MiniCheck(
                    model_name=self.model_name,
                    cache_dir=self.cache_dir
                )
        return self._scorer
    
    def check_claim(
        self,
        document: str,
        claim: str
    ) -> Tuple[bool, float]:
     
        scorer = self._get_scorer()
        pred_label, raw_prob, _, _ = scorer.score(
            docs=[document],
            claims=[claim]
        )
        return bool(pred_label[0]), float(raw_prob[0])
    
    def check_claims_batch(
        self,
        documents: List[str],
        claims: List[str]
    ) -> List[Tuple[bool, float]]:
     
        if len(documents) != len(claims):
            raise ValueError("Documents and claims must have same length")
        
        scorer = self._get_scorer()
        pred_labels, raw_probs, _, _ = scorer.score(
            docs=documents,
            claims=claims
        )
        
        return [
            (bool(label), float(prob))
            for label, prob in zip(pred_labels, raw_probs)
        ]
    
    def check_claim_against_document(
        self,
        document: str,
        claim: str
    ) -> dict:
       
        is_supported, probability = self.check_claim(document, claim)
        
        # Convert probability to confidence (0-100)
        confidence = int(probability * 100)
        
        # Determine assessment based on label and confidence
        if is_supported:
            assessment = 'supports'
            rationale = f"MiniCheck model determined the document supports the claim with {confidence}% confidence."
        else:
            # If not supported, it could be contradicting or just not mentioned
            # MiniCheck treats unsupported as contradicting
            if probability < 0.3:
                assessment = 'contradicts'
                rationale = f"MiniCheck model determined the document contradicts the claim with {100 - confidence}% confidence."
            else:
                assessment = 'irrelevant'
                rationale = f"MiniCheck model found insufficient evidence in the document (confidence: {confidence}%)."
        
        return {
            'assessment': assessment,
            'confidence': confidence if is_supported else (100 - confidence if assessment == 'contradicts' else confidence),
            'rationale': rationale,
            'key_quote': None  # MiniCheck doesn't extract quotes
        }


# Singleton instance for reuse
_client: Optional[MiniCheckClient] = None


def get_minicheck_client(
    model_name: str = 'flan-t5-large',
    cache_dir: str = './ckpts'
) -> MiniCheckClient:
 
    global _client
    if _client is None:
        _client = MiniCheckClient(model_name=model_name, cache_dir=cache_dir)
    return _client
