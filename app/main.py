from fastapi import FastAPI

from app.routes import router

app = FastAPI(
    title="Rent Comps API",
    description="Metro-level rent trends and forecasts for the 50 largest US metros.",
    version="0.1.0",
)
app.include_router(router)


@app.get("/health")
def health():
    return {"status": "ok"}