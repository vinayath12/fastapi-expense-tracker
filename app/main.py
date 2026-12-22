from fastapi import FastAPI
import logging
import time
from fastapi import Request

from app.routers.transactions import router as transactions_router
from app.routers.auth import router as auth_router
from app.core.logging import setup_logging

setup_logging()

app = FastAPI()

app.include_router(transactions_router)
app.include_router(auth_router)

logger = logging.getLogger(__name__)


@app.middleware("http")
async def log_requests(request: Request, call_next):

    start_time = time.perf_counter()

    logger.info(
        "Incoming request: method=%s, path=%s",
        request.method,
        request.url.path
    )

    try:
        response = await call_next(request)

        process_time = time.perf_counter() - start_time

        logger.info(
            "Request completed: method=%s, path=%s, status_code=%s, processing_time=%.4f seconds",
            request.method,
            request.url.path,
            response.status_code,
            process_time
        )

        response.headers["X-Process-Time"] = str(process_time)

        return response

    except Exception:
        logger.exception(
            "Unhandled error while processing request: method=%s, path=%s",
            request.method,
            request.url.path
        )
        raise

