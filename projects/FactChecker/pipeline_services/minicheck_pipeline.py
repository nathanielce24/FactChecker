"""MiniCheck-based fact-checking pipeline implementation."""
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
from .dataset_query_service import find_similar_claims
from utils.parsing import parse_json_response
from utils.prompts import load_prompt
from utils.sources import sort_urls_by_trusted_sources
from utils.webpage_parser import get_webpage_text
from clients import gemini_client as client
from clients import search_client
from clients.minicheck_client import MiniCheckClient


# Higher similarity threshold for MiniCheck pipeline
MINICHECK_SIMILARITY_THRESHOLD = 0.90


class MiniCheckPipeline(BasePipeline):
    
    def __init__(
        self,
        minicheck_model: str = 'flan-t5-large',
        cache_dir: str = './ckpts'
    ):
        self._gemini_client = client.GeminiClient()
        self._minicheck_client = MiniCheckClient(
            model_name=minicheck_model,
            cache_dir=cache_dir
        )
    
    def extract_claims(self, content: str) -> List[str]:
        template = load_prompt('extract_atomic_claims')
        prompt = template.format(content=content)
        response = self._gemini_client.get_model_response(prompt)
        data = parse_json_response(response.text)
        return data.get('claims', [])
    
    def query_dataset_for_similar_claims(
        self,
        claim: str,
        similarity_threshold: float = MINICHECK_SIMILARITY_THRESHOLD
    ) -> List[Dict]:
        # Get all similar claims without pre-filtering
        from claim_database_search.find_closest_liar_claims import find_closest_liar_claims
        from claim_database_search.find_closest_fever_claims import find_closest_fever_claims
        from claim_database_search.find_closest_scifact_claims import find_closest_scifact_claims
        
        liar_claims = find_closest_liar_claims(claim, top_k=5)
        fever_claims = find_closest_fever_claims(claim, top_k=5)
        scifact_claims = find_closest_scifact_claims(claim, top_k=5)
        
        all_claims = []
        for claims_list in [liar_claims, fever_claims, scifact_claims]:
            for c in claims_list:
                all_claims.append({
                    "claim": c["claim"],
                    "label": c["label"],
                    "similarity": c["similarity"],
                    "dataset": c["dataset"]
                })
        
        # Sort by similarity and filter by threshold
        all_claims.sort(key=lambda x: x["similarity"], reverse=True)
        return [c for c in all_claims if c["similarity"] >= similarity_threshold]
    
    def _format_dataset_evidence(self, similar_claims: List[Dict]) -> List[Dict]:
        evidence_list = []
        for claim_info in similar_claims:
            # Map dataset labels to assessment format
            label = str(claim_info['label']).lower()
            if label in ['true', 'supports', '1', 'mostly-true', 'half-true']:
                assessment = 'supports'
            elif label in ['false', 'refutes', '0', 'pants-fire', 'barely-true']:
                assessment = 'contradicts'
            else:
                assessment = 'mixed'
            
            dataset_name = claim_info.get('dataset', 'Unknown')
            evidence = {
                'assessment': assessment,
                'confidence': int(claim_info['similarity'] * 100),
                'rationale': f"{dataset_name} dataset contains verified claim '{claim_info['claim']}' with label '{claim_info['label']}' (similarity: {claim_info['similarity']:.2%})",
                'key_quote': None,
                'source_url': f"dataset:{dataset_name}:similarity={claim_info['similarity']:.4f}"
            }
            evidence_list.append(evidence)
        
        return evidence_list
    
    def generate_search_queries(self, claim: str) -> List[str]:
        template = load_prompt('generate_search_queries')
        prompt = template.format(claim=claim)
        response = self._gemini_client.get_model_response(prompt)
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
        # Use MiniCheck for fact-checking
        assessment = self._minicheck_client.check_claim_against_document(
            document=source_text,
            claim=claim
        )
        assessment['source_url'] = source_url
        return assessment
    
    def generate_final_verdict(
        self,
        claim: str,
        evidence: str
    ) -> Dict:
        template = load_prompt('summarize_final_verdict')
        prompt = template.format(claim=claim, source_assessments=evidence)
        response = self._gemini_client.get_model_response(prompt)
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
        # Collect all evidence
        assessments = []
        
        # Step 1: Query datasets for similar claims (90% threshold)
        similar_claims = self.query_dataset_for_similar_claims(claim)
        
        # Add dataset matches to running evidence
        if similar_claims:
            dataset_evidence = self._format_dataset_evidence(similar_claims)
            for evidence in dataset_evidence:
                assessments.append(json.dumps(evidence))
        
        # Step 2: Generate search queries with Gemini
        report_query_generation(tracker, claim_index, total_claims)
        queries = self.generate_search_queries(claim)
        
        # Step 3: Fetch source URLs
        urls = self.fetch_source_urls(
            queries,
            num_sources=num_sources,
            tracker=tracker,
            claim_index=claim_index,
            total_claims=total_claims
        )
        
        # Step 4: Analyze web sources with MiniCheck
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
            
            # Analyze source with MiniCheck
            assessment = self.analyze_source(claim, cleaned_url, source_text)
            assessments.append(json.dumps(assessment))
            sources_analyzed += 1
            time.sleep(0.05)
        
        # Step 5: Generate final verdict with Gemini
        report_synthesis(tracker, claim_index, total_claims)
        evidence_str = "\n\n".join(assessments)
        verdict = self.generate_final_verdict(claim, evidence_str)
        verdict['queries'] = queries
        
        return verdict
