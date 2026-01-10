#!/bin/bash
# Run all backend and frontend tests from the project root directory
# Usage: ./run_tests.sh [pytest-options]
# Example: ./run_tests.sh -v --tb=short
# Example: ./run_tests.sh -k "test_product"

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Find Python with pytest installed
if command -v python3 &> /dev/null && python3 -c "import pytest" 2>/dev/null; then
    PYTHON="python3"
elif [ -f "/Library/Frameworks/Python.framework/Versions/3.13/bin/python3" ]; then
    PYTHON="/Library/Frameworks/Python.framework/Versions/3.13/bin/python3"
else
    echo "Error: Cannot find Python with pytest installed"
    echo "Please install pytest: pip install pytest"
    exit 1
fi

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}=== Running Cash Register Service Tests ===${NC}"
$PYTHON -m pytest backend/cash-register-service/tests/ "$@"

echo ""
echo -e "${BLUE}=== Running Analytics Service Tests ===${NC}"
$PYTHON -m pytest backend/analytics-service/tests/ "$@"

echo ""
echo -e "${BLUE}=== Running Frontend Cash Register Tests ===${NC}"
cd frontend-cash-register && npm run test:run 2>/dev/null || npx vitest run
cd "$SCRIPT_DIR"

echo ""
echo -e "${BLUE}=== Running Frontend Analytics Tests ===${NC}"
cd frontend-analytics && npm run test:run 2>/dev/null || npx vitest run
cd "$SCRIPT_DIR"

echo ""
echo -e "${GREEN}=== All Tests Passed ===${NC}"

