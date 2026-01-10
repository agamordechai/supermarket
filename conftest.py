"""
Root conftest.py for running pytest from the supermarket directory.

This file ensures proper test isolation and shared fixtures across all services.
"""
import sys
from pathlib import Path

# Add backend directory to Python path for shared module access
root_path = Path(__file__).parent
backend_path = root_path / "backend"

# Insert paths at the beginning to ensure they take priority
for path in [str(backend_path), str(root_path)]:
    if path not in sys.path:
        sys.path.insert(0, path)

# Add service directories to path for test imports
cash_register_path = backend_path / "cash-register-service"
analytics_path = backend_path / "analytics-service"
for path in [str(cash_register_path), str(analytics_path)]:
    if path not in sys.path:
        sys.path.insert(0, path)
