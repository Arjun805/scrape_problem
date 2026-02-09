import feedparser
import ssl
import urllib.request
from typing import Dict, List, Any
from datetime import datetime
from ..collectors.base_collector import BaseCollector
from ..config.collector_config import CollectorConfig


class RSSCollector(BaseCollector):
    """Collector for RSS feeds with SSL certificate handling."""
    
    def __init__(self):
        super().__init__()
        self.config = CollectorConfig()
        # Create SSL context that doesn't verify certificates (for macOS compatibility)
        self._setup_ssl_context()
    
    def _setup_ssl_context(self):
        """Setup SSL context to handle certificate issues on macOS."""
        try:
            # Create unverified context for RSS feeds
            ssl._create_default_https_context = ssl._create_unverified_context
        except Exception as e:
            self.logger.warning(f"Could not setup SSL context: {e}")
    
    def get_name(self) -> str:
        return "rss"
    
    def collect(self) -> List[Dict[str, Any]]:
        """
        Collect articles from RSS feeds.
        
        Returns:
            List of article data
        """
        collected_data = []
        
        for feed_url in self.config.RSS_FEEDS:
            feed_url = feed_url.strip()
            if not feed_url:
                continue
            
            try:
                self.logger.info(f"Fetching RSS feed: {feed_url}")
                feed = feedparser.parse(feed_url)
                
                # Check for feed errors
                if hasattr(feed, 'bozo') and feed.bozo:
                    self.logger.warning(f"Feed parsing warning for {feed_url}: {feed.get('bozo_exception', 'Unknown error')}")
                
                feed_title = feed.feed.get('title', 'Unknown Feed')
                
                # Check if we got any entries
                if not feed.entries:
                    self.logger.warning(f"No entries found in feed: {feed_url}")
                    continue
                
                # Limit items per feed
                entries = feed.entries[:self.config.RSS_MAX_ITEMS_PER_FEED]
                
                for entry in entries:
                    # Parse published date
                    published = None
                    if hasattr(entry, 'published_parsed') and entry.published_parsed:
                        try:
                            published = datetime(*entry.published_parsed[:6]).isoformat()
                        except:
                            pass
                    elif hasattr(entry, 'updated_parsed') and entry.updated_parsed:
                        try:
                            published = datetime(*entry.updated_parsed[:6]).isoformat()
                        except:
                            pass
                    
                    collected_data.append({
                        'title': entry.get('title', 'No Title'),
                        'link': entry.get('link', ''),
                        'description': entry.get('summary', entry.get('description', '')),
                        'published': published,
                        'author': entry.get('author', ''),
                        'feed_title': feed_title,
                        'feed_url': feed_url,
                        'tags': [tag.term for tag in entry.get('tags', [])]
                    })
                
                self.logger.info(f"Collected {len(entries)} items from {feed_title}")
                
            except Exception as e:
                self.logger.error(f"Error fetching RSS feed {feed_url}: {str(e)}")
                # Continue with other feeds even if one fails
                continue
        
        self.logger.info(f"Total collected {len(collected_data)} items from RSS feeds")
        return collected_data