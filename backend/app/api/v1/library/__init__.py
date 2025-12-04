from fastapi import APIRouter
from .endpoints import router as library_router

router = APIRouter()

# Include library endpoints
router.include_router(library_router)

@router.get("/health")
async def health_check():
    return {"status": "healthy", "service": "library"}