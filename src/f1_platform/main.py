from fastapi import FastAPI

app = FastAPI(
    title="Formula 1 Intelligence Platform API",
    description="API foundation for the Formula 1 Intelligence Platform.",
    version="0.1.0",
)


@app.get("/health", tags=["operations"])
def health() -> dict[str, str]:
    """Report that the API process is ready to serve requests."""
    return {"status": "ok"}
