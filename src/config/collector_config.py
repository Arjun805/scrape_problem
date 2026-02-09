import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class CollectorConfig:
    """Configuration management for data collectors."""
    
    # GitHub Configuration
    GITHUB_TOKEN = os.getenv('GITHUB_TOKEN', '')
    GITHUB_TRENDING_URL = 'https://api.github.com/search/repositories'
    GITHUB_MAX_RESULTS = 30
    
    # arXiv Configuration
    ARXIV_API_URL = 'http://export.arxiv.org/api/query'
    ARXIV_MAX_RESULTS = int(os.getenv('ARXIV_MAX_RESULTS', '50'))
    ARXIV_CATEGORIES = os.getenv('ARXIV_CATEGORIES', 'cs.AI,cs.LG,cs.CL').split(',')
    
    # RSS Configuration
    RSS_FEEDS = os.getenv('RSS_FEEDS', 'https://hnrss.org/frontpage').split(',')
    RSS_MAX_ITEMS_PER_FEED = 20
    
    # HackerNews Configuration
    HACKERNEWS_MAX_RESULTS = int(os.getenv('HACKERNEWS_MAX_RESULTS', '50'))
    
    # Reddit Configuration
    REDDIT_SUBREDDITS = os.getenv('REDDIT_SUBREDDITS', 
        'programming,MachineLearning,artificial,technology,datascience,Python,startups,SideProject'
    ).split(',')
    REDDIT_POSTS_PER_SUBREDDIT = int(os.getenv('REDDIT_POSTS_PER_SUBREDDIT', '10'))
    
    # Dev.to Configuration
    DEVTO_MAX_RESULTS = int(os.getenv('DEVTO_MAX_RESULTS', '50'))
    
    # Output Configuration
    DATA_OUTPUT_DIR = os.getenv('DATA_OUTPUT_DIR', 'data')
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    
    @classmethod
    def get_github_headers(cls) -> dict:
        """Get headers for GitHub API requests."""
        headers = {
            'Accept': 'application/vnd.github.v3+json',
        }
        if cls.GITHUB_TOKEN:
            headers['Authorization'] = f'token {cls.GITHUB_TOKEN}'
        return headers
    
    @classmethod
    def validate_config(cls) -> bool:
        """Validate that required configuration is present."""
        if not cls.GITHUB_TOKEN:
            print("ℹ️  Note: GITHUB_TOKEN not set. GitHub API rate limits will be restricted.")
        
        # Create output directory if it doesn't exist
        os.makedirs(cls.DATA_OUTPUT_DIR, exist_ok=True)
        
        return True
