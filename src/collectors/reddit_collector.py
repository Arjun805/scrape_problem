import requests
from typing import Dict, List, Any
from datetime import datetime
from ..collectors.base_collector import BaseCollector
from ..config.collector_config import CollectorConfig


class RedditCollector(BaseCollector):
    """Collector for Reddit posts from tech-related subreddits."""
    
    def __init__(self):
        super().__init__()
        self.config = CollectorConfig()
        self.base_url = "https://www.reddit.com"
        # Default tech subreddits
        self.subreddits = getattr(self.config, 'REDDIT_SUBREDDITS', [
            'programming', 'MachineLearning', 'artificial', 'technology',
            'datascience', 'Python', 'javascript', 'webdev', 'learnpython',
            'coding', 'cscareerquestions', 'startups', 'SideProject'
        ])
    
    def get_name(self) -> str:
        return "reddit"
    
    def _get_headers(self) -> dict:
        """Get headers for Reddit API requests."""
        return {
            'User-Agent': 'IdeaNow Data Collector Bot 1.0 (by /u/ideanow_bot)'
        }
    
    def collect(self) -> List[Dict[str, Any]]:
        """
        Collect hot posts from tech subreddits.
        
        Returns:
            List of post data
        """
        collected_data = []
        posts_per_subreddit = getattr(self.config, 'REDDIT_POSTS_PER_SUBREDDIT', 10)
        
        for subreddit in self.subreddits:
            try:
                self.logger.info(f"Fetching posts from r/{subreddit}...")
                
                # Use Reddit's JSON API (no authentication required)
                url = f"{self.base_url}/r/{subreddit}/hot.json"
                params = {'limit': posts_per_subreddit}
                
                response = requests.get(
                    url, 
                    headers=self._get_headers(), 
                    params=params,
                    timeout=15
                )
                response.raise_for_status()
                
                data = response.json()
                
                for post in data.get('data', {}).get('children', []):
                    post_data = post.get('data', {})
                    
                    # Skip stickied/pinned posts
                    if post_data.get('stickied'):
                        continue
                    
                    # Convert Unix timestamp
                    created_utc = post_data.get('created_utc')
                    timestamp = None
                    if created_utc:
                        timestamp = datetime.fromtimestamp(created_utc).isoformat()
                    
                    collected_data.append({
                        'id': post_data.get('id', ''),
                        'title': post_data.get('title', ''),
                        'url': post_data.get('url', ''),
                        'selftext': post_data.get('selftext', '')[:500],  # Limit text length
                        'author': post_data.get('author', ''),
                        'subreddit': post_data.get('subreddit', subreddit),
                        'score': post_data.get('score', 0),
                        'upvote_ratio': post_data.get('upvote_ratio', 0),
                        'num_comments': post_data.get('num_comments', 0),
                        'created_at': timestamp,
                        'permalink': f"https://reddit.com{post_data.get('permalink', '')}",
                        'is_self': post_data.get('is_self', False),
                        'link_flair_text': post_data.get('link_flair_text', ''),
                    })
                
                self.logger.info(f"Collected posts from r/{subreddit}")
                
            except requests.exceptions.RequestException as e:
                self.logger.warning(f"Error fetching r/{subreddit}: {str(e)}")
                continue
            except Exception as e:
                self.logger.warning(f"Error processing r/{subreddit}: {str(e)}")
                continue
        
        self.logger.info(f"Total collected {len(collected_data)} posts from Reddit")
        return collected_data
