import requests
from typing import Dict, List, Any
from datetime import datetime, timedelta
from ..collectors.base_collector import BaseCollector
from ..config.collector_config import CollectorConfig


class GitHubCollector(BaseCollector):
    """Collector for GitHub trending repositories and activity."""
    
    def __init__(self):
        super().__init__()
        self.config = CollectorConfig()
    
    def get_name(self) -> str:
        return "github"
    
    def collect(self) -> List[Dict[str, Any]]:
        """
        Collect trending GitHub repositories.
        
        Returns:
            List of repository data
        """
        collected_data = []
        
        # Get trending repositories from the last week
        date_filter = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
        
        params = {
            'q': f'created:>{date_filter}',
            'sort': 'stars',
            'order': 'desc',
            'per_page': self.config.GITHUB_MAX_RESULTS
        }
        
        try:
            response = requests.get(
                self.config.GITHUB_TRENDING_URL,
                headers=self.config.get_github_headers(),
                params=params,
                timeout=30
            )
            response.raise_for_status()
            
            data = response.json()
            
            for repo in data.get('items', []):
                collected_data.append({
                    'id': repo['id'],
                    'name': repo['name'],
                    'full_name': repo['full_name'],
                    'description': repo.get('description', ''),
                    'url': repo['html_url'],
                    'stars': repo['stargazers_count'],
                    'forks': repo['forks_count'],
                    'language': repo.get('language', 'Unknown'),
                    'created_at': repo['created_at'],
                    'updated_at': repo['updated_at'],
                    'topics': repo.get('topics', []),
                    'owner': {
                        'login': repo['owner']['login'],
                        'url': repo['owner']['html_url']
                    }
                })
            
            self.logger.info(f"Collected {len(collected_data)} repositories from GitHub")
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Error fetching GitHub data: {str(e)}")
            raise
        
        return collected_data