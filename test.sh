#!/bin/bash
set -e

# Test script for update_or_create feature
# Usage: ./test.sh [base|new]

case "$1" in
  base)
    echo "Running base test suite..."
    ./scripts/test-sqlite.sh tests/table/test_objects.py
    ;;
  new)
    echo "Running new update_or_create tests..."
    ./scripts/test-sqlite.sh tests/query/methods/test_update_or_create.py
    ;;
  *)
    echo "Usage: $0 {base|new}"
    echo "  base - Run base repository tests"
    echo "  new  - Run new update_or_create feature tests"
    exit 1
    ;;
esac
