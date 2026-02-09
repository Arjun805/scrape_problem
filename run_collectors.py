#!/usr/bin/env python3
"""
Alternative entry point using run_collectors.py directly.

This allows running with: python run_collectors.py
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from src.pipeline.run_collectors import main

if __name__ == '__main__':
    sys.exit(main())
