#!/usr/bin/env python3
"""
Main entry point for the data collection pipeline.

This script can be run directly with: python main.py
Or use the module approach: python -m src.pipeline.run_collectors
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.pipeline.run_collectors import main

if __name__ == '__main__':
    sys.exit(main())