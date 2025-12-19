from fastapi import APIRouter


router = APIRouter(tags=["test"], prefix="/test")

@router.get("/")
async def root():
    return {"message": "Hello World"}