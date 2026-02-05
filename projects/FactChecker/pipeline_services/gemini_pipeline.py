"""Gemini-based fact-checking pipeline implementation."""
import json
import time
from typing import Dict, List, Optional, Callable

from .base_pipeline import BasePipeline
from .progress_tracker import (
    ProgressTracker,
    report_query_generation,
    report_source_retrieval,
    report_source_analysis,
    report_synthesis
)
from .dataset_query_service import find_similar_claims, SIMILARITY_THRESHOLD
from utils.parsing import parse_json_response
from utils.prompts import load_prompt
from utils.sources import sort_urls_by_trusted_sources
from utils.webpage_parser import get_webpage_text
from clients import gemini_client as client
from clients import search_client


class GeminiPipeline(BasePipeline):
  
    def __init__(self):
        self._client = client.GeminiClient()
    
    def extract_claims(self, content: str) -> List[str]:
        template = load_prompt('extract_atomic_claims')
        prompt = template.format(content=content)
        response = self._client.get_model_response(prompt)
        data = parse_json_response(response.text)
        return data.get('claims', [])
    
    def query_dataset_for_similar_claims(
        self,
        claim: str,
        similarity_threshold: float = SIMILARITY_THRESHOLD
    ) -> List[Dict]:
        similar_claims = find_similar_claims(claim, top_k=5)
        # Filter by threshold (find_similar_claims already filters by SIMILARITY_THRESHOLD)
        return [c for c in similar_claims if c['similarity'] >= similarity_threshold]
    
    def generate_search_queries(self, claim: str) -> List[str]:
        template = load_prompt('generate_search_queries')
        prompt = template.format(claim=claim)
        response = self._client.get_model_response(prompt)
        data = parse_json_response(response.text)
        return data.get('queries', [])
    
    def fetch_source_urls(
        self,
        queries: List[str],
        num_sources: int = 20,
        tracker: ProgressTracker = None,
        claim_index: int = 0,
        total_claims: int = 1
    ) -> List[str]:
        urls = []
        total_queries = len(queries)
        
        for i, query in enumerate(queries):
            if tracker and tracker.is_active():
                report_source_retrieval(tracker, claim_index, total_claims, i, total_queries)
            
            time.sleep(1)  # Rate limiting
            if query.strip():
                search_results = search_client.get_result_urls(
                    query.strip(),
                    num_results=num_sources
                )
                urls.extend(search_results)
        
        return sort_urls_by_trusted_sources(urls)
    
    def analyze_source(
        self,
        claim: str,
        source_url: str,
        source_text: str
    ) -> Dict:
        template = load_prompt('assess_claim_with_source')
        prompt = template.format(claim=claim, source=source_text)
        response = self._client.get_model_response(prompt)
        data = parse_json_response(response.text)
        data['source_url'] = source_url
        return data
    
    def _assess_dataset_match(self, claim: str) -> Optional[Dict]:
        from .dataset_query_service import get_similar_claims_string
        
        dataset_claims = get_similar_claims_string(claim)
        if not dataset_claims:
            return None
        
        template = load_prompt('assess_claim_dataset_match')
        prompt = template.format(claim=claim, dataset_claims=dataset_claims)
        response = self._client.get_model_response(prompt)
        data = parse_json_response(response.text)
        return data
    
    def generate_final_verdict(
        self,
        claim: str,
        evidence: str
    ) -> Dict:
        template = load_prompt('summarize_final_verdict')
        prompt = template.format(claim=claim, source_assessments=evidence)
        response = self._client.get_model_response(prompt)
        data = parse_json_response(response.text)
        return data
    
    def check_claim(
        self,
        claim: str,
        num_sources: int = 20,
        max_sources_to_analyze: int = 5,
        tracker: ProgressTracker = None,
        claim_index: int = 0,
        total_claims: int = 1
    ) -> Dict:
        # Generate search queries
        report_query_generation(tracker, claim_index, total_claims)
        queries = self.generate_search_queries(claim)
        
        # Fetch source URLs
        urls = self.fetch_source_urls(
            queries,
            num_sources=num_sources,
            tracker=tracker,
            claim_index=claim_index,
            total_claims=total_claims
        )
        
        # Collect evidence
        assessments = []
        
        # First check dataset for matches
        dataset_evidence = self._assess_dataset_match(claim)
        if dataset_evidence:
            assessments.append(json.dumps(dataset_evidence))
        
        # Analyze web sources
        sources_analyzed = 0
        for i, url in enumerate(urls):
            if sources_analyzed >= max_sources_to_analyze:
                break
            
            if tracker and tracker.is_active():
                report_source_analysis(
                    tracker, claim_index, total_claims,
                    sources_analyzed + 1, max_sources_to_analyze
                )
            
            # Clean and validate URL
            cleaned_url = url.strip() if url else None
            if not cleaned_url or not cleaned_url.startswith(('http://', 'https://')):
                continue
            
            # Fetch source text
            source_text = get_webpage_text(cleaned_url)
            if not source_text:
                continue
            
            source_text = source_text[:8000]  # Limit text length
            
            # Analyze source
            assessment = self.analyze_source(claim, cleaned_url, source_text)
            assessments.append(json.dumps(assessment))
            sources_analyzed += 1
            time.sleep(0.05)
        
        # Generate final verdict
        report_synthesis(tracker, claim_index, total_claims)
        evidence_str = "\n\n".join(assessments)
        verdict = self.generate_final_verdict(claim, evidence_str)
        verdict['queries'] = queries
        
        return verdict
