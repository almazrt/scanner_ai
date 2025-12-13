#!/usr/bin/env python3
"""Check if all dependencies are installed."""
import sys

missing = []
try:
    import langchain
except ImportError:
    missing.append("langchain")
try:
    import langchain_openai
except ImportError:
    missing.append("langchain-openai")
try:
    import langchain_core
except ImportError:
    missing.append("langchain-core")
try:
    import httpx
except ImportError:
    missing.append("httpx")
try:
    import requests
except ImportError:
    missing.append("requests")
try:
    import dotenv
except ImportError:
    missing.append("python-dotenv")
try:
    import pydantic
except ImportError:
    missing.append("pydantic")

if missing:
    print("Missing dependencies:")
    for dep in missing:
        print(f"  - {dep}")
    print(f"\nTo install, run:")
    print(f"  pip install {' '.join(missing)}")
    sys.exit(1)
else:
    print("All dependencies are installed!")
    sys.exit(0)
