import sys
import os
import threading
import time
from typing import Dict, List, Any
from datetime import datetime

# Add parent directory to path to import from src
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(current_dir))
sys.path.insert(0, project_root)

# Import ammeters
from Ammeters.Circutor_Ammeter import CircutorAmmeter
from Ammeters.Entes_Ammeter import EntesAmmeter
from Ammeters.Greenlee_Ammeter import GreenleeAmmeter

from .test_framework import AmmeterTestFramework
from src.utils.logger import TestLogger


class AmmeterComparisonTest:
    """
    Class for comparing multiple ammeter measurements

    Purpose: Test all ammeters simultaneously and analyze differences
    """

    def __init__(self):
        """Initialize the comparison test"""
        # Initialize logger
        self.logger = TestLogger("ammeter_comparison")
        
        # Start ammeter emulators
        self.start_emulators()

        # Initialize framework
        # From src/testing/, go up 3 levels to reach project root
        current_file = os.path.abspath(__file__)
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(current_file)))
        config_path = os.path.join(project_root, "config", "config.yaml")

        if not os.path.exists(config_path):
            raise FileNotFoundError(f"Configuration file not found: {config_path}")

        self.framework = AmmeterTestFramework(config_path)
        self.ammeter_types = ["greenlee", "entes", "circutor"]
    def start_emulators(self):
        """Start all ammeter emulators"""
        self.logger.info("🚀 Starting ammeter emulators...")

        # Start each ammeter in a separate thread
        threading.Thread(target=self._run_greenlee_emulator, daemon=True).start()
        threading.Thread(target=self._run_entes_emulator, daemon=True).start()
        threading.Thread(target=self._run_circutor_emulator, daemon=True).start()

        # Wait for servers to start
        self.logger.info("   Waiting for emulators to initialize...")
        time.sleep(3)
        self.logger.info("✅ Emulators started successfully!")

    def _run_greenlee_emulator(self):
        """Run Greenlee emulator"""
        greenlee = GreenleeAmmeter(5000)
        greenlee.start_server()

    def _run_entes_emulator(self):
        """Run ENTES emulator"""
        entes = EntesAmmeter(5001)
        entes.start_server()

    def _run_circutor_emulator(self):
        """Run CIRCUTOR emulator"""
        circutor = CircutorAmmeter(5002)
        circutor.start_server()

    def run_comparison_test(self, measurements_per_ammeter: int = 5) -> Dict[str, Any]:
        """
        Run comparison test on all ammeters

        Args:
            measurements_per_ammeter: Number of measurements per ammeter

        Returns:
            Dictionary containing all test results
        """
        self.logger.info("Starting Ammeter Comparison Test...")
        self.logger.info("This will test all available ammeters and compare their readings.")

        all_results = {}

        self.logger.info("=" * 60)
        self.logger.info("AMMETER COMPARISON TEST")
        self.logger.info("=" * 60)

        # Test each ammeter
        for ammeter_type in self.ammeter_types:
            self.logger.info(f"🔍 Testing {ammeter_type.upper()} ammeter...")

            try:
                result = self.framework.measure_ammeter(ammeter_type, measurements_per_ammeter)
                all_results[ammeter_type] = result
                self.logger.info(f"✅ {ammeter_type} test completed successfully")

            except Exception as e:
                self.logger.error(f"❌ {ammeter_type} test failed: {e}")
                all_results[ammeter_type] = {
                    "ammeter": ammeter_type,
                    "measurements": [],
                    "timestamps": [],
                    "statistics": {"mean": 0, "min": 0, "max": 0, "range": 0, "count": 0},
                    "errors": [str(e)],
                    "success_rate": 0.0,
                    "test_time": datetime.now().isoformat()
                }

        return all_results

    def calculate_statistics(self, measurements: List[float]) -> Dict[str, float]:
        """
        Calculate statistical metrics for measurements

        Args:
            measurements: List of measurement values

        Returns:
            Dictionary containing statistical metrics
        """
        if not measurements:
            return {
                "mean": 0.0,
                "median": 0.0,
                "std_dev": 0.0,
                "min": 0.0,
                "max": 0.0,
                "range": 0.0
            }

        sorted_measurements = sorted(measurements)
        n = len(measurements)

        # Mean
        mean = sum(measurements) / n

        # Median
        if n % 2 == 0:
            median = (sorted_measurements[n // 2 - 1] + sorted_measurements[n // 2]) / 2
        else:
            median = sorted_measurements[n // 2]

        # Standard deviation
        variance = sum((x - mean) ** 2 for x in measurements) / n
        std_dev = variance ** 0.5

        return {
            "mean": mean,
            "median": median,
            "std_dev": std_dev,
            "min": min(measurements),
            "max": max(measurements),
            "range": max(measurements) - min(measurements)
        }

    def analyze_results(self, all_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perform comprehensive analysis of all ammeter results

        Args:
            all_results: Dictionary containing results from all ammeters

        Returns:
            Dictionary containing analysis results
        """
        analysis = {
            "individual_analysis": {},
            "comparative_analysis": {},
            "recommendations": {}
        }

        valid_results = {}

        # Analyze each ammeter individually
        for ammeter_name, result in all_results.items():
            if result["measurements"]:
                stats = self.calculate_statistics(result["measurements"])
                analysis["individual_analysis"][ammeter_name] = {
                    "statistics": stats,
                    "success_rate": result["success_rate"],
                    "measurement_count": len(result["measurements"]),
                    "error_count": len(result["errors"])
                }
                valid_results[ammeter_name] = result
            else:
                analysis["individual_analysis"][ammeter_name] = {
                    "status": "failed",
                    "error_count": len(result["errors"])
                }

        # Comparative analysis
        if len(valid_results) > 1:
            all_means = []
            stability_data = []

            for name, result in valid_results.items():
                stats = analysis["individual_analysis"][name]["statistics"]
                all_means.append(stats["mean"])
                stability_data.append((name, stats["range"]))

            # Overall statistics
            overall_mean = sum(all_means) / len(all_means)
            max_difference = max(all_means) - min(all_means)

            # Stability ranking
            stability_ranking = sorted(stability_data, key=lambda x: x[1])
            most_stable = stability_ranking[0]
            least_stable = stability_ranking[-1]

            analysis["comparative_analysis"] = {
                "overall_average": overall_mean,
                "maximum_difference": max_difference,
                "most_stable": most_stable[0],
                "least_stable": least_stable[0],
                "stability_ranking": stability_ranking
            }

            # Assessment
            if max_difference < 1.0:
                assessment = "GOOD - Measurements are relatively consistent"
                status = "PASS"
            elif max_difference < 10.0:
                assessment = "MODERATE - Some differences detected"
                status = "CAUTION"
            else:
                assessment = "POOR - Significant differences detected"
                status = "FAIL"

            analysis["comparative_analysis"]["assessment"] = assessment
            analysis["comparative_analysis"]["status"] = status

            # Recommendations
            analysis["recommendations"] = {
                "primary_ammeter": most_stable[0],
                "requires_calibration": [name for name, range_val in stability_ranking
                                         if range_val > 10.0],
                "assessment": assessment
            }

        return analysis

    def display_detailed_results(self, all_results: Dict[str, Any], analysis: Dict[str, Any]) -> None:
        """
        Display comprehensive results and analysis

        Args:
            all_results: Raw test results
            analysis: Analysis results
        """
        self.logger.info("=" * 60)
        self.logger.info("ANALYSIS & COMPARISON")
        self.logger.info("=" * 60)

        # Check if we have valid results
        valid_results = {name: result for name, result in all_results.items()
                         if result["measurements"]}

        if not valid_results:
            self.logger.error("❌ Not enough valid results for comparison")
            return

        self.logger.info("📊 DETAILED RESULTS:")

        # Individual results
        for ammeter_name, result in all_results.items():
            if result["measurements"]:
                stats = analysis["individual_analysis"][ammeter_name]["statistics"]
                self.logger.info(f"{ammeter_name.upper()}:")
                self.logger.info(f"  Average: {stats['mean']:.4f}A")
                self.logger.info(f"  Range: {stats['min']:.4f}A - {stats['max']:.4f}A")
                self.logger.info(f"  Spread: {stats['range']:.4f}A")
                self.logger.info(f"  Success Rate: {result['success_rate']:.1f}%")
                
                # Report outliers if any
                if result.get("outliers"):
                    self.logger.warning(f"  ⚠️ Outliers Detected: {len(result['outliers'])}")
                    for outlier in result["outliers"]:
                        self.logger.warning(f"    - Measurement #{outlier['index']}: {outlier['value']:.4f}A (Z-score: {outlier['z_score']:.2f})")
            else:
                self.logger.error(f"{ammeter_name.upper()}:")
                self.logger.error(f"  Status: ❌ FAILED")
                self.logger.error(f"  Errors: {len(result['errors'])}")
        
        # Threshold validation results
        if "validation" in analysis and analysis["validation"]:
            val = analysis["validation"]
            self.logger.info("✔️ THRESHOLD VALIDATION:")
            if val["overall_status"] == "PASS":
                self.logger.info(f"  Status: ✅ PASS - All measurements within thresholds")
            else:
                self.logger.error(f"  Status: ❌ FAIL - {val['total_failures']} measurement(s) out of range")
                for ammeter_name, val_result in val["validation_results"].items():
                    if val_result["status"] == "FAIL" and val_result.get("failures"):
                        self.logger.error(f"    {ammeter_name.upper()}:")
                        for failure in val_result["failures"]:
                            self.logger.error(f"      - Measurement #{failure['measurement_num']}: {failure['value']:.4f}A (expected {failure['min_allowed']}-{failure['max_allowed']})")

        # Comparative analysis
        if "comparative_analysis" in analysis and analysis["comparative_analysis"]:
            comp_analysis = analysis["comparative_analysis"]
            self.logger.info("🔍 COMPARISON ANALYSIS:")
            self.logger.info(f"  Overall Average: {comp_analysis['overall_average']:.4f}A")
            self.logger.info(f"  Maximum Difference: {comp_analysis['maximum_difference']:.4f}A")
            self.logger.info(f"  Assessment: {comp_analysis['assessment']}")
            self.logger.info(
                f"  Status: {'✅' if comp_analysis['status'] == 'PASS' else '⚠️' if comp_analysis['status'] == 'CAUTION' else '❌'} {comp_analysis['status']}")

            self.logger.info("🎯 RECOMMENDATIONS:")
            self.logger.info(
                f"  Most Stable: {comp_analysis['most_stable'].upper()} (range: {dict(comp_analysis['stability_ranking'])[comp_analysis['most_stable']]:.4f}A)")
            self.logger.info(
                f"  Least Stable: {comp_analysis['least_stable'].upper()} (range: {dict(comp_analysis['stability_ranking'])[comp_analysis['least_stable']]:.4f}A)")

            if analysis["recommendations"]["requires_calibration"]:
                self.logger.warning(
                    f"  Requires Calibration: {', '.join([name.upper() for name in analysis['recommendations']['requires_calibration']])}")

    def run_full_test(self, measurements_per_ammeter: int = 5, save_results: bool = True,
                      show_plots: bool = True) -> None:
        """
        Run the complete ammeter comparison test with all features

        Args:
            measurements_per_ammeter: Number of measurements per ammeter
            save_results: Whether to save results to file
            show_plots: Whether to display plots
        """
        try:
            # Run the comparison test
            all_results = self.run_comparison_test(measurements_per_ammeter)

            # Analyze results
            analysis = self.analyze_results(all_results)

            # Display results
            self.display_detailed_results(all_results, analysis)

            # Save results to file
            if save_results:
                self.logger.info("📁 Saving results...")
                results_file = self.framework.save_results_to_file({
                    "test_results": all_results,
                    "analysis": analysis,
                    "test_metadata": {
                        "test_date": datetime.now().isoformat(),
                        "measurements_per_ammeter": measurements_per_ammeter,
                        "total_ammeters_tested": len(self.ammeter_types)
                    }
                })
                
                # Export to CSV as well
                self.logger.info("📊 Exporting to CSV...")
                csv_file = self.framework.save_results_to_csv(all_results)

            # Create and display plots
            if show_plots:
                self.logger.info("📊 Generating visualization plots...")
                self.framework.create_measurement_plots(all_results)

            self.logger.info("=" * 60)
            self.logger.info("TEST COMPLETED SUCCESSFULLY")
            self.logger.info("=" * 60)

        except KeyboardInterrupt:
            self.logger.warning("⚠️ Test interrupted by user")
        except Exception as e:
            self.logger.error(f"❌ Test failed with error: {e}")
            raise


def main():
    """Main function to run the ammeter comparison test"""
    # Create test instance
    test = AmmeterComparisonTest()

    # Run the full test with all features
    test.run_full_test(
        measurements_per_ammeter=5,
        save_results=True,
        show_plots=True
    )


if __name__ == "__main__":
    main()