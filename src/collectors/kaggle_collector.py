import requests
from typing import Dict, List, Any
from datetime import datetime
from bs4 import BeautifulSoup
from ..collectors.base_collector import BaseCollector
from ..config.collector_config import CollectorConfig


class KaggleCollector(BaseCollector):
    """Collector for Kaggle datasets and competitions."""
    
    def __init__(self):
        super().__init__()
        self.config = CollectorConfig()
        self.base_url = "https://www.kaggle.com/api/i/datasets.DatasetService"
    
    def get_name(self) -> str:
        return "kaggle"
    
    def collect(self) -> List[Dict[str, Any]]:
        """
        Collect trending datasets and competitions from Kaggle.
        Uses public API endpoints that don't require authentication.
        
        Returns:
            List of dataset/competition data
        """
        collected_data = []
        
        # Collect from Kaggle's public datasets page
        try:
            self.logger.info("Fetching datasets from Kaggle...")
            
            # Use the public datasets listing page
            datasets_url = "https://www.kaggle.com/datasets?sort=votes"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            }
            
            response = requests.get(datasets_url, headers=headers, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Find dataset cards/links
            dataset_links = soup.find_all('a', href=lambda x: x and '/datasets/' in x if x else False)
            
            seen_urls = set()
            for link in dataset_links[:50]:
                href = link.get('href', '')
                if href and '/datasets/' in href and href not in seen_urls:
                    seen_urls.add(href)
                    
                    # Extract dataset info from the link
                    title = link.get_text(strip=True) or href.split('/')[-1]
                    
                    if title and len(title) > 3:  # Filter out empty/short titles
                        collected_data.append({
                            'id': href.replace('/datasets/', ''),
                            'title': title[:200],
                            'url': f"https://www.kaggle.com{href}" if href.startswith('/') else href,
                            'source': 'kaggle',
                            'type': 'dataset',
                            'collected_at': datetime.now().isoformat()
                        })
            
            self.logger.info(f"Collected {len(collected_data)} datasets from Kaggle")
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Error fetching Kaggle data: {str(e)}")
        except Exception as e:
            self.logger.error(f"Error parsing Kaggle data: {str(e)}")
        
        # Also try to get competitions
        try:
            self.logger.info("Fetching competitions from Kaggle...")
            
            competitions_url = "https://www.kaggle.com/competitions"
            response = requests.get(competitions_url, headers=headers, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            comp_links = soup.find_all('a', href=lambda x: x and '/competitions/' in x if x else False)
            
            seen_urls = set()
            for link in comp_links[:30]:
                href = link.get('href', '')
                if href and '/competitions/' in href and href not in seen_urls:
                    seen_urls.add(href)
                    
                    title = link.get_text(strip=True) or href.split('/')[-1]
                    
                    if title and len(title) > 3:
                        collected_data.append({
                            'id': href.replace('/competitions/', ''),
                            'title': title[:200],
                            'url': f"https://www.kaggle.com{href}" if href.startswith('/') else href,
                            'source': 'kaggle',
                            'type': 'competition',
                            'collected_at': datetime.now().isoformat()
                        })
            
            self.logger.info(f"Total collected {len(collected_data)} items from Kaggle")
            
        except Exception as e:
            self.logger.warning(f"Error fetching Kaggle competitions: {str(e)}")
        
        return collected_data
