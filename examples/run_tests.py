from src.testing.test_framework import AmmeterTestFramework
from src.utils.logger import TestLogger

def main():
    # Initialize logger
    logger = TestLogger("run_tests")
    
    # Initialize test framework
    framework = AmmeterTestFramework()
    
    # Run tests for all ammeter types
    ammeter_types = ["greenlee", "entes", "circutor"]
    results = {}
    
    for ammeter_type in ammeter_types:
        logger.info(f"Testing {ammeter_type} ammeter...")
        results[ammeter_type] = framework.run_test()
        
    # Compare results
    for ammeter_type, result in results.items():
        logger.info(f"Results for {ammeter_type}:")

if __name__ == "__main__":
    main() 