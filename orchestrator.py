"""
Orchestrator — conditional logic for the pipeline (if needed).
"""

def should_continue(state: dict) -> str:
    """
    Decide whether to continue or end the pipeline.
    For now, always continue to analyze.
    """
    # Placeholder for future conditional logic
    return "analyze"