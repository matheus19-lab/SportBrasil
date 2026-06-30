# tests/conftest.py
# Garante que o pytest encontre o módulo 'database' em backend/
import sys
import os

sys.path.insert(
    0,
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend"))
)
