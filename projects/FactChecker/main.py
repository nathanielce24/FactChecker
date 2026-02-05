"""Main entry point for the Fact Checker application."""
from ui.nicegui_ui import main
from fastapi import FastAPI
from pipeline_services.orchestration_service import identify_and_check_claims

app = FastAPI()


@app.post("/gemini_query")
def gemini_query(text: str):
    result = identify_and_check_claims(
        content=text,
        pipeline_type='gemini'
    )
    return result

@app.post("/minicheck_query")
def minicheck_query(text: str):
    result = identify_and_check_claims(
        content=text,
        pipeline_type='minicheck'
    )
    return result


if __name__ == "__main__":
    main()