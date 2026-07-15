from collections.abc import Awaitable, Callable

from fastapi import Request, Response
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.adapters.opa_adapter import OPAAdapter, OPAUnavailableError


class OPAMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, opa_adapter: OPAAdapter) -> None:
        super().__init__(app)
        self.opa_adapter = opa_adapter

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        if request.url.path == "/health" or request.url.path.startswith("/health/"):
            return await call_next(request)

        roles_header = request.headers.get("X-User-Roles") or request.headers.get(
            "USER_ROLES", ""
        )
        roles = [role.strip() for role in roles_header.split(",") if role.strip()]
        opa_input = {
            "path": [part for part in request.url.path.split("/") if part],
            "roles": roles,
            "method": request.method,
        }

        try:
            is_allowed = await self.opa_adapter.check_permission(opa_input)
        except OPAUnavailableError:
            return JSONResponse(
                {"detail": "Authorization service unavailable"},
                status_code=503,
            )

        if not is_allowed:
            return JSONResponse({"detail": "Forbidden"}, status_code=403)

        return await call_next(request)
