import requests
from typing import Dict, List, Any
from datetime import datetime
from ..collectors.base_collector import BaseCollector
from ..config.collector_config import CollectorConfig


class DevToCollector(BaseCollector):
    """Collector for Dev.to tech articles using public API."""
    
    def __init__(self):
        super().__init__()
        self.config = CollectorConfig()
        self.base_url = "https://dev.to/api"
    
    def get_name(self) -> str:
        return "devto"
    
    def collect(self) -> List[Dict[str, Any]]:
        """
        Collect trending articles from Dev.to.
        
        Returns:
            List of article data
        """
        collected_data = []
        max_items = getattr(self.config, 'DEVTO_MAX_RESULTS', 50)
        
        try:
            self.logger.info("Fetching articles from Dev.to...")
            
            # Get top articles
            for page in [1, 2]:  # Get first 2 pages
                response = requests.get(
                    f"{self.base_url}/articles",
                    params={
                        'per_page': 30,
                        'page': page,
                        'top': 7  # Top articles from last 7 days
                    },
                    timeout=30
                )
                response.raise_for_status()
                
                articles = response.json()
                
                for article in articles:
                    # Convert published_at to ISO format
                    published = article.get('published_at', '')
                    
                    collected_data.append({
                        'id': article.get('id'),
                        'title': article.get('title', ''),
                        'description': article.get('description', ''),
                        'url': article.get('url', ''),
                        'author': article.get('user', {}).get('name', ''),
                        'author_username': article.get('user', {}).get('username', ''),
                        'published_at': published,
                        'tags': article.get('tag_list', []),
                        'reactions_count': article.get('public_reactions_count', 0),
                        'comments_count': article.get('comments_count', 0),
                        'reading_time_minutes': article.get('reading_time_minutes', 0),
                        'cover_image': article.get('cover_image', ''),
                    })
                
                if len(collected_data) >= max_items:
                    break
            
            self.logger.info(f"Collected {len(collected_data)} articles from Dev.to")
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Error fetching Dev.to data: {str(e)}")
            raise
        
        return collected_data[:max_items]
