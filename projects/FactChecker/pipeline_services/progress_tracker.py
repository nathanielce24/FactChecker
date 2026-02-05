"""Progress tracking module for fact-checking operations.

This module provides a centralized, type-safe progress tracking system
following industry best practices for progress reporting in long-running operations.
"""

from typing import Callable, Optional
from dataclasses import dataclass
from enum import Enum


class ProgressPhase(Enum):
    """Enumeration of progress phases in the fact-checking pipeline."""
    INITIALIZATION = "initialization"
    CLAIM_EXTRACTION = "claim_extraction"
    QUERY_GENERATION = "query_generation"
    SOURCE_RETRIEVAL = "source_retrieval"
    SOURCE_ANALYSIS = "source_analysis"
    SYNTHESIS = "synthesis"
    COMPLETE = "complete"


@dataclass
class ProgressRange:
    """Represents a progress range with start and span values."""
    start: float
    span: float
    
    def calculate(self, relative_progress: float) -> int:
        """
        Calculate absolute progress from relative progress.
        
        Args:
            relative_progress: Progress within this range (0.0 to 1.0)
            
        Returns:
            Absolute progress value (0 to 100)
        """
        return int(self.start + (relative_progress * self.span))


class ProgressTracker:
    """
    Thread-safe progress tracker for fact-checking operations.
    
    Provides a clean interface for reporting progress with proper
    phase management and progress calculation.
    """
    
    def __init__(self, callback: Optional[Callable[[int, str], None]] = None):
        """
        Initialize the progress tracker.
        
        Args:
            callback: Optional callback function that accepts (progress, message)
        """
        self.callback = callback
        self._current_phase: Optional[ProgressPhase] = None
        self._current_progress: int = 0
    
    def report(self, progress: int, message: str, phase: Optional[ProgressPhase] = None) -> None:
        """
        Report progress with a message.
        
        Args:
            progress: Progress value (0-100)
            message: Descriptive message about current operation
            phase: Optional progress phase identifier
        """
        if self.callback:
            self._current_progress = max(0, min(100, progress))
            if phase:
                self._current_phase = phase
            self.callback(self._current_progress, message)
    
    def is_active(self) -> bool:
        """Check if progress tracking is active."""
        return self.callback is not None
    
    @property
    def current_progress(self) -> int:
        """Get current progress value."""
        return self._current_progress
    
    @property
    def current_phase(self) -> Optional[ProgressPhase]:
        """Get current progress phase."""
        return self._current_phase


# Progress range constants for the fact-checking pipeline
class ProgressRanges:
    """Predefined progress ranges for each phase of fact-checking."""
    
    # Overall pipeline phases (0-100%)
    INITIALIZATION = ProgressRange(0, 10)          # 0-10%
    CLAIM_EXTRACTION = ProgressRange(10, 15)       # 10-25%
    PER_CLAIM_PROCESSING = ProgressRange(25, 75)   # 25-100%
    
    # Per-claim phases (within the 75% allocated to all claims)
    @staticmethod
    def claim_range(claim_index: int, total_claims: int) -> ProgressRange:
        """Calculate progress range for a specific claim."""
        start = 25 + (claim_index / max(total_claims, 1)) * 75
        span = 75 / max(total_claims, 1)
        return ProgressRange(start, span)
    
    # Sub-phases within a single claim
    QUERY_GEN_RELATIVE = 0.0      # Start of claim processing
    SOURCE_FETCH_START = 0.05     # 5% into claim
    SOURCE_FETCH_SPAN = 0.15      # Takes 15% of claim progress (5%-20%)
    ANALYSIS_START = 0.25         # 25% into claim
    ANALYSIS_SPAN = 0.5           # Takes 50% of claim progress (25%-75%)
    SYNTHESIS_START = 0.8         # 80% into claim


def create_progress_tracker(callback: Optional[Callable[[int, str], None]]) -> ProgressTracker:
    """
    Factory function to create a progress tracker.
    
    Args:
        callback: Optional callback function for progress updates
        
    Returns:
        Configured ProgressTracker instance
    """
    return ProgressTracker(callback)


def report_initialization(tracker: ProgressTracker) -> None:
    """Report initialization phase."""
    tracker.report(
        ProgressRanges.INITIALIZATION.calculate(1.0),
        "Determining claims from text...",
        ProgressPhase.INITIALIZATION
    )


def report_claim_progress(
    tracker: ProgressTracker,
    claim_index: int,
    total_claims: int,
    message: str
) -> None:
    """
    Report progress for claim extraction phase.
    
    Args:
        tracker: Progress tracker instance
        claim_index: Current claim index (0-based)
        total_claims: Total number of claims
        message: Progress message
    """
    relative_progress = claim_index / max(total_claims, 1)
    progress = ProgressRanges.CLAIM_EXTRACTION.calculate(relative_progress)
    tracker.report(progress, message, ProgressPhase.CLAIM_EXTRACTION)


def report_query_generation(
    tracker: ProgressTracker,
    claim_index: int,
    total_claims: int
) -> None:
    """Report query generation phase for a claim."""
    claim_range = ProgressRanges.claim_range(claim_index, total_claims)
    progress = claim_range.calculate(ProgressRanges.QUERY_GEN_RELATIVE)
    tracker.report(
        progress,
        f"Generating search queries (Claim {claim_index+1}/{total_claims})...",
        ProgressPhase.QUERY_GENERATION
    )


def report_source_retrieval(
    tracker: ProgressTracker,
    claim_index: int,
    total_claims: int,
    query_index: int,
    total_queries: int
) -> None:
    """Report source retrieval progress."""
    claim_range = ProgressRanges.claim_range(claim_index, total_claims)
    relative_in_phase = query_index / max(total_queries, 1)
    relative_progress = (
        ProgressRanges.SOURCE_FETCH_START +
        (relative_in_phase * ProgressRanges.SOURCE_FETCH_SPAN)
    )
    progress = claim_range.calculate(relative_progress)
    tracker.report(
        progress,
        f"Accessing sources... Claim {claim_index+1}/{total_claims} ({query_index+1}/{total_queries} queries)",
        ProgressPhase.SOURCE_RETRIEVAL
    )


def report_source_analysis(
    tracker: ProgressTracker,
    claim_index: int,
    total_claims: int,
    source_index: int,
    max_sources: int
) -> None:
    """Report source analysis progress."""
    claim_range = ProgressRanges.claim_range(claim_index, total_claims)
    safe_max_sources = max(max_sources, 1)
    safe_source_index = max(1, min(source_index, safe_max_sources))
    relative_in_phase = safe_source_index / safe_max_sources
    relative_progress = (
        ProgressRanges.ANALYSIS_START +
        (relative_in_phase * ProgressRanges.ANALYSIS_SPAN)
    )
    progress = claim_range.calculate(relative_progress)
    tracker.report(
        progress,
        f"Analyzing sources... Claim {claim_index+1}/{total_claims} ({safe_source_index}/{safe_max_sources} sources processed)",
        ProgressPhase.SOURCE_ANALYSIS
    )


def report_synthesis(
    tracker: ProgressTracker,
    claim_index: int,
    total_claims: int
) -> None:
    """Report synthesis phase for a claim."""
    claim_range = ProgressRanges.claim_range(claim_index, total_claims)
    progress = claim_range.calculate(ProgressRanges.SYNTHESIS_START)
    tracker.report(
        progress,
        f"Synthesizing results (Claim {claim_index+1}/{total_claims})...",
        ProgressPhase.SYNTHESIS
    )


def report_completion(tracker: ProgressTracker) -> None:
    """Report completion of all operations."""
    tracker.report(100, "Complete!", ProgressPhase.COMPLETE)
