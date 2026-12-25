from fastapi import FastAPI

app = FastAPI(
    title="Rent Comps API",
    description="Metro-level rent trends and forecasts for the 50 largest US metros.",
    version="0.1.0",
)


@app.get("/health")
def health():
    return {"status": "ok"}