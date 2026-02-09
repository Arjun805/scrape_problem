from abc import ABC, abstractmethod
from typing import Dict, List, Any
import logging

logger = logging.getLogger(__name__)


class BaseCollector(ABC):
    """Abstract base class for all data collectors."""
    
    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)
    
    @abstractmethod
    def collect(self) -> List[Dict[str, Any]]:
        """
        Collect data from the source.
        
        Returns:
            List of dictionaries containing collected data
        """
        pass
    
    @abstractmethod
    def get_name(self) -> str:
        """
        Get the name of the collector.
        
        Returns:
            String identifier for the collector
        """
        pass
    
    def validate(self, data: List[Dict[str, Any]]) -> bool:
        """
        Validate collected data.
        
        Args:
            data: List of data items to validate
            
        Returns:
            True if data is valid, False otherwise
        """
        if not isinstance(data, list):
            self.logger.error("Data must be a list")
            return False
        
        if not data:
            self.logger.warning("No data collected")
            return True
        
        # Check that each item is a dictionary
        for item in data:
            if not isinstance(item, dict):
                self.logger.error(f"Invalid data item: {item}")
                return False
        
        return True
    
    def run(self) -> List[Dict[str, Any]]:
        """
        Run the collector with validation.
        
        Returns:
            List of collected and validated data
        """
        self.logger.info(f"Starting {self.get_name()} collector...")
        
        try:
            data = self.collect()
            
            if self.validate(data):
                self.logger.info(f"Successfully collected {len(data)} items from {self.get_name()}")
                return data
            else:
                self.logger.error(f"Data validation failed for {self.get_name()}")
                return []
                
        except Exception as e:
            self.logger.error(f"Error collecting data from {self.get_name()}: {str(e)}")
            return []