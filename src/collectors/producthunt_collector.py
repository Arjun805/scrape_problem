import requests
from typing import Dict, List, Any
from datetime import datetime
from ..collectors.base_collector import BaseCollector
from ..config.collector_config import CollectorConfig


class ProductHuntCollector(BaseCollector):
    """Collector for Product Hunt trending products."""
    
    def __init__(self):
        super().__init__()
        self.config = CollectorConfig()
        # Product Hunt has a GraphQL API, but we'll use the public web scraping approach
        self.base_url = "https://www.producthunt.com"
    
    def get_name(self) -> str:
        return "producthunt"
    
    def collect(self) -> List[Dict[str, Any]]:
        """
        Collect trending products from Product Hunt.
        Uses the unofficial API endpoint for posts.
        
        Returns:
            List of product data
        """
        collected_data = []
        
        try:
            self.logger.info("Fetching products from Product Hunt...")
            
            # Use the unofficial API endpoint
            headers = {
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
                'Accept': 'application/json',
                'Referer': 'https://www.producthunt.com/',
            }
            
            # Try the frontend API
            api_url = "https://www.producthunt.com/frontend/graphql"
            
            # GraphQL query for today's posts
            query = {
                "operationName": "HomePage",
                "variables": {},
                "query": """
                    query HomePage {
                        homefeed {
                            edges {
                                node {
                                    ... on Post {
                                        id
                                        name
                                        tagline
                                        votesCount
                                        commentsCount
                                        slug
                                        createdAt
                                        topics {
                                            edges {
                                                node {
                                                    name
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                """
            }
            
            response = requests.post(api_url, json=query, headers=headers, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                posts = data.get('data', {}).get('homefeed', {}).get('edges', [])
                
                for post_edge in posts[:50]:
                    post = post_edge.get('node', {})
                    if not post or not post.get('name'):
                        continue
                    
                    # Extract topics
                    topics = []
                    for topic_edge in post.get('topics', {}).get('edges', []):
                        topic_name = topic_edge.get('node', {}).get('name')
                        if topic_name:
                            topics.append(topic_name)
                    
                    collected_data.append({
                        'id': post.get('id', ''),
                        'name': post.get('name', ''),
                        'tagline': post.get('tagline', ''),
                        'url': f"https://www.producthunt.com/posts/{post.get('slug', '')}",
                        'votes_count': post.get('votesCount', 0),
                        'comments_count': post.get('commentsCount', 0),
                        'created_at': post.get('createdAt', ''),
                        'topics': topics,
                        'source': 'producthunt'
                    })
                
                self.logger.info(f"Collected {len(collected_data)} products from Product Hunt")
            else:
                self.logger.warning(f"Product Hunt API returned status {response.status_code}")
                # Fallback: try RSS feed
                self._collect_from_rss(collected_data)
                
        except Exception as e:
            self.logger.warning(f"Error with Product Hunt API: {str(e)}, trying RSS fallback")
            self._collect_from_rss(collected_data)
        
        return collected_data
    
    def _collect_from_rss(self, collected_data: List[Dict[str, Any]]):
        """Fallback: collect from Product Hunt RSS feed."""
        try:
            import feedparser
            
            feed = feedparser.parse("https://www.producthunt.com/feed")
            
            for entry in feed.entries[:30]:
                collected_data.append({
                    'id': entry.get('id', ''),
                    'name': entry.get('title', ''),
                    'tagline': entry.get('summary', '')[:200],
                    'url': entry.get('link', ''),
                    'votes_count': 0,
                    'comments_count': 0,
                    'created_at': entry.get('published', ''),
                    'topics': [],
                    'source': 'producthunt_rss'
                })
            
            self.logger.info(f"Collected {len(collected_data)} products from Product Hunt RSS")
            
        except Exception as e:
            self.logger.error(f"Error fetching Product Hunt RSS: {str(e)}")
