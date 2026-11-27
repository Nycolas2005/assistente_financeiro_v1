from fastapi import APIRouter

from app.api.v1.endpoints.accounts import router as accounts_router
from app.api.v1.endpoints.dashboard import router as dashboard_router
from app.api.v1.endpoints.health import router as system_router
from app.api.v1.endpoints.integrations import router as integrations_router
from app.api.v1.endpoints.pluggy import router as pluggy_router
from app.api.v1.endpoints.transactions import router as transactions_router

router = APIRouter()
router.include_router(system_router)
router.include_router(pluggy_router)
router.include_router(integrations_router)
router.include_router(accounts_router)
router.include_router(transactions_router)
router.include_router(dashboard_router)
