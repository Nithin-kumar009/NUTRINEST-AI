from app.api.routes import auth, profile, health, foods, meals, exercise, assistant
from fastapi import APIRouter

router = APIRouter()

# Include all route modules
router.include_router(auth.router, prefix="/api/auth", tags=["auth"])
router.include_router(profile.router, prefix="/api/profile", tags=["profile"])
router.include_router(health.router, prefix="/api/health", tags=["health"])
router.include_router(foods.router, prefix="/api/foods", tags=["foods"])
router.include_router(meals.router, prefix="/api/meals", tags=["meals"])
router.include_router(exercise.router, prefix="/api/exercise", tags=["exercise"])
router.include_router(assistant.router, prefix="/api/assistant", tags=["assistant"])