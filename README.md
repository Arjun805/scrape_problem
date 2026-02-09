# IdeaNow Ingestion Engine

A data collection pipeline that scrapes information from multiple online sources and stores it in JSON format.

## Features

- **GitHub Collector**: Collects trending repositories, issues, and pull requests
- **arXiv Collector**: Fetches recent research papers from arXiv
- **RSS Collector**: Aggregates articles from RSS feeds
- **JSON Storage**: Saves all collected data in timestamped JSON files
- **Comprehensive Logging**: Detailed logs for monitoring and debugging

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

Copy and edit the `.env` file with your settings:

```bash
# GitHub API Token (optional but recommended)
GITHUB_TOKEN=your_github_token_here

# arXiv Configuration
ARXIV_MAX_RESULTS=50
ARXIV_CATEGORIES=cs.AI,cs.LG,cs.CL

# RSS Feed URLs (comma-separated)
RSS_FEEDS=https://rss.nytimes.com/services/xml/rss/nyt/Technology.xml

# Output Configuration
DATA_OUTPUT_DIR=data
LOG_LEVEL=INFO
```

### 3. Run the Pipeline

You can run the pipeline using either command:

```bash
python run_collectors.py
```

Or:

```bash
python -m src.pipeline.run_collectors
```

## Output

All collected data is saved to the `data/` directory with timestamped filenames:

```
data/
├── github_20260210_123456.json
├── arxiv_20260210_123456.json
└── rss_20260210_123456.json
```

Each JSON file contains:
- Collector name
- Timestamp
- Item count
- Array of collected data

## Configuration

### GitHub Collector

To use the GitHub collector without rate limits:

1. Create a personal access token at https://github.com/settings/tokens
2. Add it to your `.env` file as `GITHUB_TOKEN`

### arXiv Collector

Configure categories and result limits in `.env`:
- `ARXIV_MAX_RESULTS`: Number of papers to fetch (default: 50)
- `ARXIV_CATEGORIES`: Comma-separated arXiv categories (e.g., cs.AI,cs.LG)

### RSS Collector

Add RSS feed URLs in `.env`:
- `RSS_FEEDS`: Comma-separated list of RSS feed URLs

## Project Structure

```
ideanow-ingestion-engine/
├── src/
│   ├── collectors/
│   │   ├── base_collector.py      # Abstract base class
│   │   ├── github_collector.py    # GitHub data collector
│   │   ├── arxiv_collector.py     # arXiv paper collector
│   │   └── rss_collector.py       # RSS feed collector
│   ├── config/
│   │   └── collector_config.py    # Configuration management
│   ├── storage/
│   │   └── json_storage.py        # JSON storage layer
│   └── pipeline/
│       └── run_collectors.py      # Main orchestration script
├── data/                           # Output directory
├── logs/                           # Log files
├── .env                            # Environment configuration
├── requirements.txt                # Python dependencies
└── run_collectors.py               # Entry point
```

## Logs

Logs are written to:
- Console (stdout)
- `logs/collector.log`

Log level can be configured in `.env` with `LOG_LEVEL` (DEBUG, INFO, WARNING, ERROR).

## Extending the Pipeline

To add a new collector:

1. Create a new file in `src/collectors/`
2. Extend the `BaseCollector` class
3. Implement `collect()` and `get_name()` methods
4. Add the collector to `src/pipeline/run_collectors.py`

Example:

```python
from src.collectors.base_collector import BaseCollector

class MyCollector(BaseCollector):
    def get_name(self) -> str:
        return "my_collector"
    
    def collect(self) -> List[Dict[str, Any]]:
        # Your collection logic here
        return collected_data
```
