"""
API Data Fetcher
Demonstrates automated data extraction from public APIs with error handling and logging.
"""

import requests
import pandas as pd
import logging
from datetime import datetime
from pathlib import Path
import time

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class APIDataFetcher:
    """
    Fetches data from APIs and saves to structured formats.
    
    Example using a public API (Federal Reserve Economic Data as a concept).
    """
    
    def __init__(self, base_url, output_dir='./data', max_retries=3):
        """
        Initialize the data fetcher.
        
        Args:
            base_url: Base URL for the API
            output_dir: Directory to save fetched data
            max_retries: Maximum number of retry attempts
        """
        self.base_url = base_url
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.max_retries = max_retries
        
    def fetch_data(self, endpoint, params=None):
        """
        Fetch data from API with retry logic.
        
        Args:
            endpoint: API endpoint
            params: Query parameters
            
        Returns:
            Response data or None on failure
        """
        url = f"{self.base_url}/{endpoint}"
        
        for attempt in range(self.max_retries):
            try:
                logger.info(f"Fetching data from {endpoint} (attempt {attempt + 1}/{self.max_retries})")
                response = requests.get(url, params=params, timeout=30)
                response.raise_for_status()
                
                logger.info(f"Successfully fetched data from {endpoint}")
                return response.json()
                
            except requests.exceptions.RequestException as e:
                logger.error(f"Error fetching data: {str(e)}")
                if attempt < self.max_retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                else:
                    logger.error(f"Failed after {self.max_retries} attempts")
                    return None
    
    def transform_data(self, data):
        """
        Transform raw API data into structured format.
        
        Args:
            data: Raw API response data
            
        Returns:
            pandas DataFrame
        """
        # Example transformation - adjust based on your API structure
        if isinstance(data, list):
            df = pd.DataFrame(data)
        elif isinstance(data, dict) and 'data' in data:
            df = pd.DataFrame(data['data'])
        else:
            df = pd.DataFrame([data])
        
        logger.info(f"Transformed data: {len(df)} records")
        return df
    
    def save_data(self, df, filename=None):
        """
        Save DataFrame to CSV with timestamp.
        
        Args:
            df: pandas DataFrame
            filename: Output filename (auto-generated if None)
        """
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"data_{timestamp}.csv"
        
        output_path = self.output_dir / filename
        df.to_csv(output_path, index=False)
        logger.info(f"Data saved to {output_path}")
        return output_path
    
    def run(self, endpoint, params=None, filename=None):
        """
        Complete workflow: fetch, transform, and save data.
        
        Args:
            endpoint: API endpoint
            params: Query parameters
            filename: Output filename
            
        Returns:
            Path to saved file or None on failure
        """
        logger.info("Starting data fetch workflow")
        
        # Fetch data
        data = self.fetch_data(endpoint, params)
        if data is None:
            return None
        
        # Transform data
        df = self.transform_data(data)
        
        # Save data
        output_path = self.save_data(df, filename)
        
        logger.info("Data fetch workflow completed successfully")
        return output_path


def main():
    """
    Example usage of APIDataFetcher.
    """
    # Example: Using a public API (JSONPlaceholder for demonstration)
    fetcher = APIDataFetcher(
        base_url="https://jsonplaceholder.typicode.com",
        output_dir="./data"
    )
    
    # Fetch sample data
    output_file = fetcher.run(
        endpoint="posts",
        filename="sample_posts.csv"
    )
    
    if output_file:
        print(f"✓ Data successfully saved to {output_file}")
    else:
        print("✗ Data fetch failed")


if __name__ == "__main__":
    main()
