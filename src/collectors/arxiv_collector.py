import requests
from typing import Dict, List, Any
import xml.etree.ElementTree as ET
from ..collectors.base_collector import BaseCollector
from ..config.collector_config import CollectorConfig


class ArxivCollector(BaseCollector):
    """Collector for arXiv research papers."""
    
    def __init__(self):
        super().__init__()
        self.config = CollectorConfig()
    
    def get_name(self) -> str:
        return "arxiv"
    
    def collect(self) -> List[Dict[str, Any]]:
        """
        Collect recent papers from arXiv.
        
        Returns:
            List of paper data
        """
        collected_data = []
        
        # Build search query for specified categories
        category_query = ' OR '.join([f'cat:{cat}' for cat in self.config.ARXIV_CATEGORIES])
        
        params = {
            'search_query': category_query,
            'start': 0,
            'max_results': self.config.ARXIV_MAX_RESULTS,
            'sortBy': 'submittedDate',
            'sortOrder': 'descending'
        }
        
        try:
            response = requests.get(
                self.config.ARXIV_API_URL,
                params=params,
                timeout=30
            )
            response.raise_for_status()
            
            # Parse XML response
            root = ET.fromstring(response.content)
            
            # Define namespace
            ns = {'atom': 'http://www.w3.org/2005/Atom',
                  'arxiv': 'http://arxiv.org/schemas/atom'}
            
            for entry in root.findall('atom:entry', ns):
                # Extract paper ID from the id URL
                paper_id = entry.find('atom:id', ns).text.split('/abs/')[-1]
                
                # Extract authors
                authors = []
                for author in entry.findall('atom:author', ns):
                    name = author.find('atom:name', ns)
                    if name is not None:
                        authors.append(name.text)
                
                # Extract categories
                categories = []
                for category in entry.findall('atom:category', ns):
                    term = category.get('term')
                    if term:
                        categories.append(term)
                
                collected_data.append({
                    'id': paper_id,
                    'title': entry.find('atom:title', ns).text.strip(),
                    'summary': entry.find('atom:summary', ns).text.strip(),
                    'authors': authors,
                    'published': entry.find('atom:published', ns).text,
                    'updated': entry.find('atom:updated', ns).text,
                    'categories': categories,
                    'url': entry.find('atom:id', ns).text,
                    'pdf_url': f"https://arxiv.org/pdf/{paper_id}.pdf"
                })
            
            self.logger.info(f"Collected {len(collected_data)} papers from arXiv")
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Error fetching arXiv data: {str(e)}")
            raise
        except ET.ParseError as e:
            self.logger.error(f"Error parsing arXiv XML response: {str(e)}")
            raise
        
        return collected_data