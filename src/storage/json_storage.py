import json
import os
from datetime import datetime
from typing import Dict, List, Any
import logging

logger = logging.getLogger(__name__)


class JSONStorage:
    """Storage layer for persisting collected data to JSON files."""
    
    def __init__(self, output_dir: str = 'data'):
        """
        Initialize JSON storage.
        
        Args:
            output_dir: Directory to store JSON files
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def save(self, collector_name: str, data: List[Dict[str, Any]]) -> str:
        """
        Save collected data to a JSON file.
        
        Args:
            collector_name: Name of the collector
            data: List of data items to save
            
        Returns:
            Path to the saved file
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{collector_name}_{timestamp}.json"
        filepath = os.path.join(self.output_dir, filename)
        
        output_data = {
            'collector': collector_name,
            'timestamp': datetime.now().isoformat(),
            'count': len(data),
            'data': data
        }
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(output_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Saved {len(data)} items to {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Error saving data to {filepath}: {str(e)}")
            raise
    
    def load(self, filepath: str) -> Dict[str, Any]:
        """
        Load data from a JSON file.
        
        Args:
            filepath: Path to the JSON file
            
        Returns:
            Dictionary containing the loaded data
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            logger.info(f"Loaded data from {filepath}")
            return data
            
        except Exception as e:
            logger.error(f"Error loading data from {filepath}: {str(e)}")
            raise
    
    def list_files(self, collector_name: str = None) -> List[str]:
        """
        List all JSON files in the output directory.
        
        Args:
            collector_name: Optional filter by collector name
            
        Returns:
            List of file paths
        """
        files = []
        
        for filename in os.listdir(self.output_dir):
            if filename.endswith('.json'):
                if collector_name is None or filename.startswith(collector_name):
                    files.append(os.path.join(self.output_dir, filename))
        
        return sorted(files)