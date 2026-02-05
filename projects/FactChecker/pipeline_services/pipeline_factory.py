"""Factory for creating fact-checking pipelines."""
from typing import Literal, Optional
from .base_pipeline import BasePipeline
from .gemini_pipeline import GeminiPipeline
from .minicheck_pipeline import MiniCheckPipeline


PipelineType = Literal['gemini', 'minicheck']


def create_pipeline(
    pipeline_type: PipelineType = 'gemini',
    minicheck_model: str = 'flan-t5-large',
    cache_dir: str = './ckpts'
) -> BasePipeline:
    if pipeline_type == 'gemini':
        return GeminiPipeline()
    elif pipeline_type == 'minicheck':
        return MiniCheckPipeline(
            minicheck_model=minicheck_model,
            cache_dir=cache_dir
        )
    else:
        raise ValueError(
            f"Unknown pipeline type: {pipeline_type}. "
            f"Valid options are: 'gemini', 'minicheck'"
        )


def get_available_pipelines() -> dict:
    return {
        'gemini': {
            'name': 'Gemini Pipeline',
            'description': 'Uses Google Gemini for all NLP tasks including '
                          'claim extraction, source analysis, and verdict generation.',
            'pros': ['Rich natural language understanding', 'Detailed explanations', 
                    'Extracts relevant quotes'],
            'cons': ['Higher API costs', 'Rate limited']
        },
        'minicheck': {
            'name': 'MiniCheck Pipeline',
            'description': 'Uses MiniCheck for efficient source analysis with '
                          'Gemini for claim extraction and final verdict.',
            'pros': ['Faster source analysis', 'Lower cost for source checking',
                    'Higher 90% threshold for dataset matching'],
            'cons': ['Less detailed source explanations', 'No quote extraction']
        }
    }
