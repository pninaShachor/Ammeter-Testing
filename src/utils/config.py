import yaml
from typing import Dict

def load_config(config_path: str) -> Dict:
    """
    Load configuration from YAML file
    
    Args:
        config_path: Path to configuration file
        
    Returns:
        Dictionary with configuration values
    """
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)
