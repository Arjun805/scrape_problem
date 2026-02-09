import requests
from typing import Dict, List, Any
from datetime import datetime
from ..collectors.base_collector import BaseCollector
from ..config.collector_config import CollectorConfig


class HackerNewsCollector(BaseCollector):
    """Collector for Hacker News top stories using the official API."""
    
    def __init__(self):
        super().__init__()
        self.config = CollectorConfig()
        self.base_url = "https://hacker-news.firebaseio.com/v0"
    
    def get_name(self) -> str:
        return "hackernews"
    
    def collect(self) -> List[Dict[str, Any]]:
        """
        Collect top stories from Hacker News.
        
        Returns:
            List of story data
        """
        collected_data = []
        max_items = getattr(self.config, 'HACKERNEWS_MAX_RESULTS', 50)
        
        try:
            # Get top story IDs
            response = requests.get(f"{self.base_url}/topstories.json", timeout=30)
            response.raise_for_status()
            story_ids = response.json()[:max_items]
            
            self.logger.info(f"Fetching {len(story_ids)} stories from Hacker News...")
            
            for story_id in story_ids:
                try:
                    # Fetch individual story details
                    story_response = requests.get(f"{self.base_url}/item/{story_id}.json", timeout=10)
                    story_response.raise_for_status()
                    story = story_response.json()
                    
                    if story and story.get('type') == 'story':
                        # Convert Unix timestamp to ISO format
                        timestamp = None
                        if story.get('time'):
                            timestamp = datetime.fromtimestamp(story['time']).isoformat()
                        
                        collected_data.append({
                            'id': story['id'],
                            'title': story.get('title', ''),
                            'url': story.get('url', f"https://news.ycombinator.com/item?id={story['id']}"),
                            'score': story.get('score', 0),
                            'author': story.get('by', ''),
                            'comments_count': story.get('descendants', 0),
                            'timestamp': timestamp,
                            'type': story.get('type', 'story'),
                            'hn_url': f"https://news.ycombinator.com/item?id={story['id']}"
                        })
                        
                except Exception as e:
                    self.logger.warning(f"Error fetching story {story_id}: {str(e)}")
                    continue
            
            self.logger.info(f"Collected {len(collected_data)} stories from Hacker News")
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Error fetching Hacker News data: {str(e)}")
            raise
        
        return collected_data
