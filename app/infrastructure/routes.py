from fastapi import APIRouter, Path
from fastapi.responses import PlainTextResponse


router = APIRouter(prefix="/v1", tags=["Admin"])


@router.get("/admin/users/{user_name}", response_class=PlainTextResponse)
async def get_user(
    user_name: str = Path(..., description="The name of the user"),
) -> str:
    return f"Hello, {user_name}. You can read users."


@router.post("/admin/users/{user_name}", response_class=PlainTextResponse)
async def update_user(
    user_name: str = Path(..., description="The name of the user"),
) -> str:
    return f"Hello, {user_name}. You can edit users."
