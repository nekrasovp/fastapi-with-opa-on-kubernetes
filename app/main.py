from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.adapters.opa_adapter import OPAAdapter
from app.core.config import settings
from app.infrastructure.middleware import OPAMiddleware
from app.infrastructure.routes import router


opa_adapter = OPAAdapter(
    settings.OPA_SERVER_URL,
    settings.OPA_HEALTH_URL,
)


@asynccontextmanager
async def lifespan(_: FastAPI):
    yield
    await opa_adapter.close()


app = FastAPI(title=settings.APP_NAME, lifespan=lifespan)
app.add_middleware(OPAMiddleware, opa_adapter=opa_adapter)
app.include_router(router)


@app.get("/health/liveness")
async def liveness() -> dict[str, str]:
    return {"status": "alive"}


@app.get("/health/readiness", response_model=None)
async def readiness():
    if not await opa_adapter.is_ready():
        return JSONResponse({"status": "not ready"}, status_code=503)
    return {"status": "ready"}
