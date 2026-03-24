import socket
import time
import json
import os
from datetime import datetime
from typing import List, Dict, Any, Optional
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from ..utils.config import load_config
from ..utils.logger import TestLogger


class AmmeterTestFramework:
    """
    Main framework class for managing ammeter tests

    Purpose: Provide tools for testing multiple ammeters and comparing results
    """

    def __init__(self, config_path: str = "../config/config.yaml"):
        """
        Initialize the test framework

        Args:
            config_path: Path to configuration file
        """
        # Initialize logger
        self.logger = TestLogger("test_framework")
        
        if not os.path.exists(config_path):
            raise FileNotFoundError(f"Configuration file not found: {config_path}")
        
        self.config = load_config(config_path)

        # Get test settings from config or use defaults
        testing_config = self.config.get('testing', {})
        sampling_config = testing_config.get('sampling', {})

        self.default_measurements = sampling_config.get('measurements_count') or 5
        self.default_timeout = 5.0

        # Hardcoded ammeter configs since they're commented out in config
        self.ammeter_configs = {
            "greenlee": {
                "port": 5000,
                "command": b'MEASURE_GREENLEE -get_measurement'
            },
            "entes": {
                "port": 5001,
                "command": b'MEASURE_ENTES -get_data'
            },
            "circutor": {
                "port": 5002,
                "command": b'MEASURE_CIRCUTOR -get_measurement'
            }
        }

        # Override with config values if they exist and are not None
        config_ammeters = self.config.get('ammeters')
        if config_ammeters is not None:
            for ammeter_name, ammeter_config in config_ammeters.items():
                if ammeter_config:
                    self.ammeter_configs[ammeter_name] = {
                        "port": ammeter_config.get('port'),
                        "command": ammeter_config.get('command', '').encode('utf-8')
                    }

        # Create results directory
        self.results_dir = "test_results"
        os.makedirs(self.results_dir, exist_ok=True)

    def _measure_with_retry(self, port: int, command: bytes, max_retries: int = 3, initial_delay: float = 0.5) -> Optional[float]:
        """
        Attempt to measure ammeter with retry logic and exponential backoff
        
        Args:
            port: Port number of the ammeter
            command: Command to send to ammeter
            max_retries: Maximum number of retry attempts (default: 3)
            initial_delay: Initial delay in seconds before first retry (default: 0.5)
            
        Returns:
            Current value as float, or None if all retries failed
        """
        for attempt in range(max_retries):
            try:
                # Create socket and connect
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                    sock.settimeout(self.default_timeout)
                    sock.connect(('localhost', port))

                    # Send command
                    sock.send(command)

                    # Receive response
                    response = sock.recv(1024).decode('utf-8').strip()
                    current_value = float(response)
                    
                    # Log success
                    if attempt > 0:
                        self.logger.info(f"  ✅ Connection succeeded on attempt {attempt + 1}/{max_retries}")
                    
                    return current_value

            except socket.timeout:
                error_msg = f"Socket timeout (attempt {attempt + 1}/{max_retries})"
                if attempt < max_retries - 1:
                    delay = initial_delay * (2 ** attempt)  # Exponential backoff
                    self.logger.warning(f"  ⚠️ {error_msg}, retrying in {delay:.2f}s...")
                    time.sleep(delay)
                else:
                    self.logger.error(f"  ❌ {error_msg} - giving up")
                    
            except ConnectionRefusedError:
                error_msg = f"Connection refused - ammeter not available (attempt {attempt + 1}/{max_retries})"
                if attempt < max_retries - 1:
                    delay = initial_delay * (2 ** attempt)
                    self.logger.warning(f"  ⚠️ {error_msg}, retrying in {delay:.2f}s...")
                    time.sleep(delay)
                else:
                    self.logger.error(f"  ❌ {error_msg} - giving up")
                    
            except Exception as e:
                error_msg = f"Unexpected error: {str(e)} (attempt {attempt + 1}/{max_retries})"
                if attempt < max_retries - 1:
                    delay = initial_delay * (2 ** attempt)
                    self.logger.warning(f"  ⚠️ {error_msg}, retrying in {delay:.2f}s...")
                    time.sleep(delay)
                else:
                    self.logger.error(f"  ❌ {error_msg} - giving up")
        
        return None

    def measure_ammeter(self, ammeter_name: str, measurements_count: Optional[int] = None) -> Dict[str, Any]:
        """
        Measure current from a specific ammeter multiple times

        Args:
            ammeter_name: Name of the ammeter to test
            measurements_count: Number of measurements to take

        Returns:
            Dictionary containing measurement results and metadata
        """
        if measurements_count is None:
            measurements_count = self.default_measurements

        if ammeter_name not in self.ammeter_configs:
            raise ValueError(f"Unknown ammeter: {ammeter_name}")

        config = self.ammeter_configs[ammeter_name]
        port = config["port"]
        command = config["command"]

        self.logger.info(f"Starting test for {ammeter_name} ammeter ({measurements_count} measurements)...")

        measurements = []
        timestamps = []
        errors = []

        for i in range(measurements_count):
            # Record timestamp
            timestamp = datetime.now()
            
            # Use retry logic to measure ammeter
            current_value = self._measure_with_retry(port, command, max_retries=3, initial_delay=0.5)
            
            if current_value is not None:
                # Measurement succeeded
                measurements.append(current_value)
                timestamps.append(timestamp)
                self.logger.info(f"  Measurement {i + 1}/{measurements_count}: {current_value:.4f}A")
            else:
                # All retries failed
                error_msg = f"Failed to get measurement after 3 retries"
                errors.append(f"Measurement {i + 1}: {error_msg}")
                self.logger.error(f"  Error in measurement {i + 1}: {error_msg}")

            # Small delay between measurements
            time.sleep(0.1)

        # Calculate statistics
        if measurements:
            stats = {
                "mean": sum(measurements) / len(measurements),
                "min": min(measurements),
                "max": max(measurements),
                "range": max(measurements) - min(measurements),
                "count": len(measurements)
            }
            # Detect outliers
            outliers = self._detect_outliers(measurements)
        else:
            stats = {
                "mean": 0.0,
                "min": 0.0,
                "max": 0.0,
                "range": 0.0,
                "count": 0
            }
            outliers = []

        return {
            "ammeter": ammeter_name,
            "measurements": measurements,
            "timestamps": timestamps,
            "statistics": stats,
            "errors": errors,
            "success_rate": (len(measurements) / measurements_count) * 100,
            "test_time": datetime.now().isoformat(),
            "outliers": outliers
        }

    def save_results_to_file(self, results: Dict[str, Any], filename: Optional[str] = None) -> str:
        """
        Save test results to JSON file

        Args:
            results: Test results dictionary
            filename: Optional custom filename

        Returns:
            Path to saved file
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"ammeter_test_results_{timestamp}.json"

        filepath = os.path.join(self.results_dir, filename)

        # Convert datetime objects to strings for JSON serialization
        serializable_results = self._make_json_serializable(results)

        with open(filepath, 'w') as f:
            json.dump(serializable_results, f, indent=2)

        self.logger.info(f"📁 Results saved to: {filepath}")
        return filepath

    def _make_json_serializable(self, obj):
        """Convert datetime objects to strings for JSON serialization"""
        if isinstance(obj, datetime):
            return obj.isoformat()
        elif isinstance(obj, dict):
            return {key: self._make_json_serializable(value) for key, value in obj.items()}
        elif isinstance(obj, list):
            return [self._make_json_serializable(item) for item in obj]
        else:
            return obj

    def _detect_outliers(self, measurements: List[float]) -> List[Dict[str, Any]]:
        """
        Detect outliers using IQR method (Interquartile Range)
        
        Args:
            measurements: List of measurement values
            
        Returns:
            List of outlier dictionaries with value and z-score
        """
        if len(measurements) < 3:
            return []
        
        measurements_array = np.array(measurements)
        Q1 = np.percentile(measurements_array, 25)
        Q3 = np.percentile(measurements_array, 75)
        IQR = Q3 - Q1
        
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        
        mean = np.mean(measurements_array)
        std = np.std(measurements_array) + 1e-10  # Avoid division by zero
        
        outliers = []
        for i, value in enumerate(measurements):
            if value < lower_bound or value > upper_bound:
                z_score = (value - mean) / std
                outliers.append({
                    "index": i + 1,
                    "value": value,
                    "z_score": z_score,
                    "severity": "high" if abs(z_score) > 3 else "moderate"
                })
        
        return outliers

    def save_results_to_csv(self, all_results: Dict[str, Any], filename: Optional[str] = None) -> str:
        """
        Export test results to CSV format
        
        Args:
            all_results: Dictionary containing results for all ammeters
            filename: Optional custom filename
            
        Returns:
            Path to saved CSV file
        """
        rows = []
        
        for ammeter_name, result in all_results.items():
            for i, measurement in enumerate(result['measurements']):
                rows.append({
                    'ammeter': ammeter_name.upper(),
                    'measurement_num': i + 1,
                    'current_A': round(measurement, 6),
                    'mean_A': round(result['statistics']['mean'], 6),
                    'std_dev_A': round(result['statistics']['range'], 6),
                    'success_rate': result['success_rate']
                })
        
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"ammeter_test_results_{timestamp}.csv"
        
        filepath = os.path.join(self.results_dir, filename)
        df = pd.DataFrame(rows)
        df.to_csv(filepath, index=False)
        
        self.logger.info(f"📊 Results exported to CSV: {filepath}")
        return filepath

    def validate_against_thresholds(self, all_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate measurements against configured thresholds
        
        Args:
            all_results: Dictionary containing results for all ammeters
            
        Returns:
            Dictionary with validation results and failures
        """
        validation_results = {}
        failures = []
        
        for ammeter_name, result in all_results.items():
            if ammeter_name not in self.ammeter_configs:
                continue
                
            config = self.ammeter_configs[ammeter_name]
            thresholds = config.get("thresholds")
            
            if not thresholds:
                validation_results[ammeter_name] = {"status": "no_thresholds"}
                continue
            
            min_threshold = thresholds.get("min", 0)
            max_threshold = thresholds.get("max", float('inf'))
            
            ammeter_failures = []
            for i, measurement in enumerate(result['measurements']):
                if measurement < min_threshold or measurement > max_threshold:
                    ammeter_failures.append({
                        "measurement_num": i + 1,
                        "value": round(measurement, 6),
                        "min_allowed": min_threshold,
                        "max_allowed": max_threshold,
                        "status": "OUT_OF_RANGE"
                    })
                    failures.append((ammeter_name, i + 1, measurement))
            
            validation_results[ammeter_name] = {
                "status": "PASS" if not ammeter_failures else "FAIL",
                "thresholds": {"min": min_threshold, "max": max_threshold},
                "failures": ammeter_failures
            }
        
        return {
            "validation_results": validation_results,
            "total_failures": len(failures),
            "overall_status": "PASS" if len(failures) == 0 else "FAIL"
        }

    def create_measurement_plots(self, all_results: Dict[str, Dict[str, Any]], save_plots: bool = True) -> None:
        """
        Create visualization plots for measurement results

        Args:
            all_results: Dictionary containing results for all ammeters
            save_plots: Whether to save plots to files
        """
        # Set up the plot style
        plt.style.use('default')
        plt.rcParams.update({'font.size': 9})

        # Create figure with proper spacing
        fig = plt.figure(figsize=(15, 10))

        # Prepare data for plotting
        ammeter_names = []
        means = []
        ranges = []
        all_measurements = {}
        colors = ['#2E86AB', '#A23B72', '#F18F01', '#C73E1D', '#592E83']

        for i, (name, result) in enumerate(all_results.items()):
            if result['measurements']:
                ammeter_names.append(name.upper())
                means.append(result['statistics']['mean'])
                ranges.append(result['statistics']['range'])
                all_measurements[name] = result['measurements']

        # Create subplots with more space for title
        gs = fig.add_gridspec(2, 2, hspace=0.4, wspace=0.3,
                              left=0.08, right=0.95, top=0.8, bottom=0.1)

        # Add main title with proper spacing
        fig.suptitle('Ammeter Comparison Test Results', fontsize=14, fontweight='bold', y=0.95)

        # Plot 1: Bar chart of average measurements
        ax1 = fig.add_subplot(gs[0, 0])
        bars1 = ax1.bar(ammeter_names, means, color=colors[:len(ammeter_names)],
                        alpha=0.8, edgecolor='black', linewidth=1)
        ax1.set_title('Average Current Measurements', fontweight='bold', fontsize=11, pad=15)
        ax1.set_ylabel('Current (A)', fontsize=10)
        ax1.tick_params(axis='x', rotation=0, labelsize=9)
        ax1.tick_params(axis='y', labelsize=8)
        ax1.grid(True, alpha=0.3, axis='y')

        # Add value labels on bars
        for bar, value in zip(bars1, means):
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width() / 2., height + max(means) * 0.02,
                     f'{value:.3f}A', ha='center', va='bottom', fontweight='bold', fontsize=8)

        # Plot 2: Range comparison
        ax2 = fig.add_subplot(gs[0, 1])
        bars2 = ax2.bar(ammeter_names, ranges, color=colors[:len(ammeter_names)],
                        alpha=0.8, edgecolor='black', linewidth=1)
        ax2.set_title('Measurement Range (Stability)', fontweight='bold', fontsize=11, pad=15)
        ax2.set_ylabel('Range (A)', fontsize=10)
        ax2.tick_params(axis='x', rotation=0, labelsize=9)
        ax2.tick_params(axis='y', labelsize=8)
        ax2.grid(True, alpha=0.3, axis='y')

        # Add value labels on bars
        for bar, value in zip(bars2, ranges):
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width() / 2., height + max(ranges) * 0.02,
                     f'{value:.3f}A', ha='center', va='bottom', fontweight='bold', fontsize=8)

        # Plot 3: Individual measurements over time
        ax3 = fig.add_subplot(gs[1, 0])
        for i, (name, measurements) in enumerate(all_measurements.items()):
            measurement_numbers = list(range(1, len(measurements) + 1))
            ax3.plot(measurement_numbers, measurements,
                     marker='o', label=name.upper(),
                     color=colors[i], linewidth=2, markersize=5, alpha=0.8)

        ax3.set_title('Measurements Over Time', fontweight='bold', fontsize=11, pad=15)
        ax3.set_xlabel('Measurement Number', fontsize=10)
        ax3.set_ylabel('Current (A)', fontsize=10)
        ax3.legend(loc='best', fontsize=8)
        ax3.grid(True, alpha=0.3)
        ax3.tick_params(labelsize=8)

        # Plot 4: Box plot for distribution comparison
        ax4 = fig.add_subplot(gs[1, 1])
        box_data = [measurements for measurements in all_measurements.values()]
        box_labels = [name.upper() for name in all_measurements.keys()]

        box_plot = ax4.boxplot(box_data, labels=box_labels, patch_artist=True,
                               boxprops=dict(linewidth=1.2),
                               whiskerprops=dict(linewidth=1.2),
                               capprops=dict(linewidth=1.2),
                               medianprops=dict(linewidth=1.5, color='red'))

        ax4.set_title('Measurement Distribution', fontweight='bold', fontsize=11, pad=15)
        ax4.set_ylabel('Current (A)', fontsize=10)
        ax4.tick_params(axis='x', rotation=0, labelsize=9)
        ax4.tick_params(axis='y', labelsize=8)
        ax4.grid(True, alpha=0.3, axis='y')

        # Color the box plots
        for patch, color in zip(box_plot['boxes'], colors[:len(box_data)]):
            patch.set_facecolor(color)
            patch.set_alpha(0.7)

        # Save plots
        if save_plots:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            plot_filename = f"ammeter_comparison_plots_{timestamp}.png"
            plot_filepath = os.path.join(self.results_dir, plot_filename)
            plt.savefig(plot_filepath, dpi=300, bbox_inches='tight', facecolor='white')
            self.logger.info(f"📊 Plots saved to: {plot_filepath}")

        plt.show()