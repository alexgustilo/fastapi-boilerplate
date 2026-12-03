import importlib
import importlib.util
import pkgutil

from fastapi import APIRouter

import app.features as features_pkg

# Features mounted at the root instead of under /api/v1
ROOT_LEVEL = {"health"}

api_router = APIRouter()

# Auto-discovery: every app/features/<name>/router.py that exposes `router` is included.
for module in pkgutil.iter_modules(features_pkg.__path__):
    if not module.ispkg or module.name in ROOT_LEVEL:
        continue
    path = f"app.features.{module.name}.router"
    if importlib.util.find_spec(path):
        api_router.include_router(importlib.import_module(path).router)
