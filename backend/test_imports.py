#!/usr/bin/env python
import sys
print("Testing imports...", file=sys.stderr)
try:
    print("  - FastAPI...", end=" ", file=sys.stderr)
    from fastapi import FastAPI
    print("OK", file=sys.stderr)
    
    print("  - Settings...", end=" ", file=sys.stderr)
    from app.core.config import settings
    print("OK", file=sys.stderr)
    
    print("  - ProjectScanner...", end=" ", file=sys.stderr)
    from app.services.project_scanner import ProjectScanner
    print("OK", file=sys.stderr)
    
    print("  - ProjectSummarizer...", end=" ", file=sys.stderr)
    from app.services.summarizer import ProjectSummarizer
    print("OK", file=sys.stderr)
    
    print("  - Main app...", end=" ", file=sys.stderr)
    from app.main import app
    print("OK", file=sys.stderr)
    
    print("\n✓ All imports successful!", file=sys.stderr)
except Exception as e:
    import traceback
    print(f"\n✗ ERROR: {e}", file=sys.stderr)
    traceback.print_exc()
    sys.exit(1)
