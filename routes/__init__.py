from fastapi import APIRouter

from routes import applications, auth, grades

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(applications.router, prefix="/applications")
api_router.include_router(grades.router, prefix="/grades")
