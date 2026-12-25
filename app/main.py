import logging
import time
import uuid

from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse

from app.limits import add_cache_header, check_rate_limit
from app.routes import router

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("rent_comps_api")

app = FastAPI(
    title="Rent Comps API",
    description=(
        "Metro-level rent trends and forecasts for the 50 largest US metros.\n\n"
        "Rent data: Zillow Observed Rent Index (ZORI), provided by Zillow. "
        "Jobs: US Bureau of Labor Statistics. Forecasts are my own and are not "
        "endorsed by Zillow."
    ),
    version="0.1.0",
)
app.include_router(
    router, dependencies=[Depends(check_rate_limit), Depends(add_cache_header)]
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    request_id = uuid.uuid4().hex[:12]
    started = time.perf_counter()

    try:
        response = await call_next(request)
    except Exception:
        logger.exception("request_id=%s unexpected error", request_id)
        response = JSONResponse(
            status_code=500,
            content={"detail": f"Something went wrong. Request ID: {request_id}"},
        )

    logger.info(
        "request_id=%s client=%s method=%s path=%s status=%s ms=%.1f",
        request_id,
        getattr(request.state, "client_name", "-"),
        request.method,
        request.url.path,
        response.status_code,
        (time.perf_counter() - started) * 1000,
    )
    response.headers["X-Request-ID"] = request_id
    return response


@app.get("/health")
def health():
    return {"status": "ok"}