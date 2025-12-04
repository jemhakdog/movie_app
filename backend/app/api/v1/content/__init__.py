from fastapi import APIRouter
from . import endpoints

router = APIRouter()

@router.get("/health")
async def health_check():
    return {"status": "healthy", "service": "content"}

# Include content discovery endpoints
router.include_router(endpoints.router, prefix="/discovery", tags=["content-discovery"])