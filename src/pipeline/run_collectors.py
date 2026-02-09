#!/usr/bin/env python3
"""
Data Collection Pipeline Runner

This script orchestrates the execution of all data collectors and saves
the collected data to JSON files.
"""

import logging
import sys
from pathlib import Path

# Add parent directory to path to allow imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.collectors import (
    GitHubCollector, 
    ArxivCollector, 
    RSSCollector,
    HackerNewsCollector,
    RedditCollector,
    KaggleCollector,
    DevToCollector,
    ProductHuntCollector
)
from src.storage.json_storage import JSONStorage
from src.config.collector_config import CollectorConfig


def setup_logging():
    """Configure logging for the pipeline."""
    log_level = getattr(logging, CollectorConfig.LOG_LEVEL, logging.INFO)
    
    # Create logs directory if it doesn't exist
    Path('logs').mkdir(exist_ok=True)
    
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('logs/collector.log')
        ]
    )


def main():
    """Main pipeline execution function."""
    print("=" * 70)
    print("🚀 Starting IdeaNow Data Collection Pipeline")
    print("=" * 70)
    
    # Setup logging
    setup_logging()
    logger = logging.getLogger(__name__)
    
    # Validate configuration
    if not CollectorConfig.validate_config():
        logger.error("Configuration validation failed")
        sys.exit(1)
    
    # Initialize storage
    storage = JSONStorage(CollectorConfig.DATA_OUTPUT_DIR)
    
    # Initialize all collectors
    collectors = [
        # Core collectors
        GitHubCollector(),
        ArxivCollector(),
        RSSCollector(),
        
        # New expanded collectors
        HackerNewsCollector(),
        RedditCollector(),
        DevToCollector(),
        ProductHuntCollector(),
        KaggleCollector(),
    ]
    
    print(f"\n📊 Running {len(collectors)} collectors...")
    
    # Run each collector
    results = {}
    for i, collector in enumerate(collectors, 1):
        collector_name = collector.get_name()
        print(f"\n{'─' * 70}")
        print(f"[{i}/{len(collectors)}] 🔍 Running {collector_name.upper()} Collector")
        print(f"{'─' * 70}")
        
        try:
            # Collect data
            data = collector.run()
            
            if data:
                # Save to storage
                filepath = storage.save(collector_name, data)
                results[collector_name] = {
                    'success': True,
                    'count': len(data),
                    'filepath': filepath
                }
                print(f"✅ Successfully collected {len(data)} items")
                print(f"   📁 Saved to: {filepath}")
            else:
                results[collector_name] = {
                    'success': False,
                    'count': 0,
                    'error': 'No data collected'
                }
                print(f"⚠️  No data collected")
                
        except Exception as e:
            logger.error(f"Error running {collector_name} collector: {str(e)}")
            results[collector_name] = {
                'success': False,
                'count': 0,
                'error': str(e)
            }
            print(f"❌ Error: {str(e)}")
    
    # Print summary
    print(f"\n{'=' * 70}")
    print("📈 Collection Summary")
    print(f"{'=' * 70}")
    
    total_items = 0
    successful_collectors = 0
    
    # Group by status
    successful = []
    failed = []
    
    for collector_name, result in results.items():
        if result['success']:
            successful.append((collector_name, result['count']))
            total_items += result['count']
            successful_collectors += 1
        else:
            failed.append((collector_name, result.get('error', 'Unknown error')))
    
    # Print successful collectors
    if successful:
        print("\n✅ Successful:")
        for name, count in successful:
            print(f"   • {name.upper()}: {count} items")
    
    # Print failed collectors
    if failed:
        print("\n⚠️  Needs attention:")
        for name, error in failed:
            print(f"   • {name.upper()}: {error[:50]}")
    
    print(f"\n{'─' * 70}")
    print(f"📊 Total: {total_items} items from {successful_collectors}/{len(collectors)} collectors")
    print(f"📁 Data saved to: {CollectorConfig.DATA_OUTPUT_DIR}/")
    print(f"{'=' * 70}")
    
    return 0 if successful_collectors > 0 else 1


if __name__ == '__main__':
    sys.exit(main())