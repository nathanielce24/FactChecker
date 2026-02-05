
import json
from typing import Literal, Optional, Callable

from .pipeline_factory import create_pipeline, get_available_pipelines, PipelineType
from .base_pipeline import BasePipeline


def identify_and_check_claims(
    content: str,
    num_sources: int = 20,
    max_claims: int = 10,
    progress_callback: Optional[Callable[[int, str], None]] = None,
    pipeline_type: PipelineType = 'gemini'
) -> dict:
    pipeline = create_pipeline(pipeline_type)
    
    return pipeline.check_content(
        content=content,
        num_sources=num_sources,
        max_claims=max_claims,
        max_sources_to_analyze=min(num_sources, 5),
        progress_callback=progress_callback
    )


__all__ = [
    'identify_and_check_claims',
    'create_pipeline',
    'get_available_pipelines',
    'PipelineType',
    'BasePipeline',
]


if __name__ == "__main__":
    print("Testing Gemini pipeline...")
    result = identify_and_check_claims(
        "Health care reform legislation is likely to mandate free sex change surgeries.",
        pipeline_type='gemini'
    )
    print(json.dumps(result, indent=2))
    
    print("\nTesting MiniCheck pipeline...")
    result = identify_and_check_claims(
        "Health care reform legislation is likely to mandate free sex change surgeries.",
        pipeline_type='minicheck'
    )
    print(json.dumps(result, indent=2))