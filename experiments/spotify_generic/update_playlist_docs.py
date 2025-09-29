#!/usr/bin/env python3
"""
Spotify Playlist Documentation Update Workflow

This script orchestrates the entire playlist update process by running:
1. fetch_playlists.py - Fetch current data from Spotify API
2. compare_playlists.py - Compare with existing documentation
3. generate_playlist_csv.py - Generate CSV output

Features:
- Multiple execution modes (full, fetch-only, compare-only, csv-only)
- Progress indicators and error handling
- Dependency checking and prerequisite validation
- Comprehensive summary reporting
- Handles cases where previous steps haven't been run

Usage:
    python update_playlist_docs.py [mode] [options]

Modes:
    full        - Run all three scripts in sequence (default)
    fetch       - Run only fetch_playlists.py
    compare     - Run only compare_playlists.py
    csv         - Run only generate_playlist_csv.py
    help        - Show this help message
"""

import os
import sys
import json
import time
import argparse
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class PlaylistWorkflowManager:
    """Main class to manage the playlist documentation update workflow."""

    def __init__(self, base_dir: str = None):
        """Initialize the workflow manager."""
        self.base_dir = Path(base_dir) if base_dir else Path(__file__).parent
        self.scripts = {
            'fetch': self.base_dir / 'fetch_playlists.py',
            'compare': self.base_dir / 'compare_playlists.py',
            'csv': self.base_dir / 'generate_playlist_csv.py'
        }
        self.start_time = None
        self.execution_log = []

    def log_step(self, message: str, status: str = "INFO"):
        """Log a workflow step with timestamp."""
        timestamp = datetime.now().strftime('%H:%M:%S')
        log_entry = {
            'timestamp': timestamp,
            'message': message,
            'status': status
        }
        self.execution_log.append(log_entry)

        if status == "INFO":
            print(f"[{timestamp}] ℹ️  {message}")
        elif status == "SUCCESS":
            print(f"[{timestamp}] ✅ {message}")
        elif status == "WARNING":
            print(f"[{timestamp}] ⚠️  {message}")
        elif status == "ERROR":
            print(f"[{timestamp}] ❌ {message}")

    def check_dependencies(self) -> bool:
        """Check if all required dependencies are installed."""
        self.log_step("Checking dependencies...")

        try:
            # Check if required scripts exist
            missing_scripts = []
            for name, script_path in self.scripts.items():
                if not script_path.exists():
                    missing_scripts.append(name)

            if missing_scripts:
                self.log_step(f"Missing required scripts: {', '.join(missing_scripts)}", "ERROR")
                return False

            # Check Python environment
            try:
                import spotipy
                import dotenv
                self.log_step("Dependencies verified: spotipy, python-dotenv", "SUCCESS")
            except ImportError as e:
                self.log_step(f"Missing Python packages: {e}", "ERROR")
                self.log_step("Install dependencies with: uv add -r requirements.txt", "WARNING")
                return False

            return True

        except Exception as e:
            self.log_step(f"Error checking dependencies: {e}", "ERROR")
            return False

    def check_prerequisites(self, mode: str) -> bool:
        """Check if prerequisites for the selected mode are met."""
        self.log_step(f"Checking prerequisites for mode: {mode}")

        if mode in ['full', 'compare', 'csv']:
            # Check if API data exists
            data_dir = self.base_dir / 'data'
            json_files = list(data_dir.glob('spotify_playlists_*.json')) if data_dir.exists() else []

            if not json_files:
                if mode == 'compare':
                    self.log_step("No API data found. Run fetch mode first.", "WARNING")
                    return False
                elif mode == 'csv':
                    self.log_step("No API data found. Run fetch mode first.", "WARNING")
                    return False

        if mode in ['full', 'csv']:
            # Check if comparison data exists
            comparison_dir = self.base_dir / 'comparison_results'
            json_files = list(comparison_dir.glob('playlist_comparison_*.json')) if comparison_dir.exists() else []

            if not json_files and mode == 'csv':
                self.log_step("No comparison data found. Run compare mode first.", "WARNING")
                return False

        if mode in ['full', 'compare']:
            # Check if markdown file exists
            markdown_file = self.base_dir / 'playlist_organization.md'
            if not markdown_file.exists():
                self.log_step(f"Markdown file not found: {markdown_file}", "WARNING")
                self.log_step("Comparison will treat all playlists as new.", "WARNING")

        return True

    def run_script(self, script_name: str, script_path: Path) -> bool:
        """Run a Python script and return success status."""
        try:
            self.log_step(f"Running {script_name}...")

            # Use uv run to ensure proper environment
            cmd = [sys.executable, str(script_path)]

            # Run the script
            result = subprocess.run(
                cmd,
                cwd=self.base_dir,
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )

            if result.returncode == 0:
                self.log_step(f"{script_name} completed successfully", "SUCCESS")
                return True
            else:
                self.log_step(f"{script_name} failed with exit code {result.returncode}", "ERROR")
                if result.stdout:
                    self.log_step(f"Output: {result.stdout.strip()}")
                if result.stderr:
                    self.log_step(f"Error: {result.stderr.strip()}", "ERROR")
                return False

        except subprocess.TimeoutExpired:
            self.log_step(f"{script_name} timed out after 5 minutes", "ERROR")
            return False
        except Exception as e:
            self.log_step(f"Error running {script_name}: {e}", "ERROR")
            return False

    def run_fetch(self) -> bool:
        """Run the fetch playlists script."""
        return self.run_script("fetch_playlists.py", self.scripts['fetch'])

    def run_compare(self) -> bool:
        """Run the compare playlists script."""
        return self.run_script("compare_playlists.py", self.scripts['compare'])

    def run_csv(self) -> bool:
        """Run the CSV generation script."""
        return self.run_script("generate_playlist_csv.py", self.scripts['csv'])

    def generate_summary(self) -> str:
        """Generate a comprehensive summary of the workflow execution."""
        if not self.execution_log:
            return "No workflow execution data available."

        summary = []
        summary.append("PLAYLIST DOCUMENTATION UPDATE SUMMARY")
        summary.append("=" * 50)
        summary.append("")

        # Execution time
        if self.start_time:
            end_time = datetime.now()
            duration = end_time - self.start_time
            summary.append(f"Total execution time: {duration.total_seconds():.1f}s")
            summary.append("")

        # Step results
        summary.append("EXECUTION STEPS:")
        for log_entry in self.execution_log:
            status_icon = {
                "INFO": "ℹ️",
                "SUCCESS": "✅",
                "WARNING": "⚠️",
                "ERROR": "❌"
            }.get(log_entry['status'], "•")

            summary.append(f"  {log_entry['timestamp']} {status_icon} {log_entry['message']}")

        summary.append("")

        # Check for output files
        output_files = []

        # Check for latest data file
        data_dir = self.base_dir / 'data'
        if data_dir.exists():
            json_files = list(data_dir.glob('spotify_playlists_*.json'))
            if json_files:
                json_files.sort(reverse=True)
                output_files.append(f"📄 Latest API data: {json_files[0].name}")

        # Check for latest comparison file
        comparison_dir = self.base_dir / 'comparison_results'
        if comparison_dir.exists():
            comp_files = list(comparison_dir.glob('playlist_comparison_*.json'))
            if comp_files:
                comp_files.sort(reverse=True)
                output_files.append(f"📊 Latest comparison: {comp_files[0].name}")

            md_files = list(comparison_dir.glob('playlist_comparison_*.md'))
            if md_files:
                md_files.sort(reverse=True)
                output_files.append(f"📋 Latest report: {md_files[0].name}")

        # Check for latest CSV file
        csv_dir = self.base_dir / 'csv_output'
        if csv_dir.exists():
            csv_files = list(csv_dir.glob('spotify_playlists_*.csv'))
            if csv_files:
                csv_files.sort(reverse=True)
                output_files.append(f"📈 Latest CSV: {csv_files[0].name}")

            txt_files = list(csv_dir.glob('playlist_summary_*.txt'))
            if txt_files:
                txt_files.sort(reverse=True)
                output_files.append(f"📋 Latest summary: {txt_files[0].name}")

        if output_files:
            summary.append("OUTPUT FILES:")
            for file_info in output_files:
                summary.append(f"  {file_info}")
            summary.append("")

        # Recommendations
        summary.append("RECOMMENDATIONS:")
        has_errors = any(entry['status'] == 'ERROR' for entry in self.execution_log)

        if has_errors:
            summary.append("  • Review error messages above and fix issues before retrying")
            summary.append("  • Check your Spotify API credentials in .env file")
            summary.append("  • Ensure you have sufficient API quota remaining")
        else:
            summary.append("  • Workflow completed successfully!")
            summary.append("  • Review the generated CSV and comparison reports")
            summary.append("  • Update your playlist_organization.md if needed")

        return "\n".join(summary)

    def run_workflow(self, mode: str = 'full') -> bool:
        """Run the complete workflow based on the specified mode."""
        self.start_time = datetime.now()
        self.execution_log = []

        self.log_step(f"Starting playlist documentation update workflow (mode: {mode})")

        # Check dependencies
        if not self.check_dependencies():
            return False

        # Check prerequisites
        if not self.check_prerequisites(mode):
            if mode in ['compare', 'csv']:
                self.log_step("Prerequisites not met. Exiting.", "ERROR")
                return False

        # Execute based on mode
        success = True

        if mode == 'full':
            success &= self.run_fetch()
            if success:
                time.sleep(1)  # Brief pause between scripts
                success &= self.run_compare()
            if success:
                time.sleep(1)  # Brief pause between scripts
                success &= self.run_csv()

        elif mode == 'fetch':
            success = self.run_fetch()

        elif mode == 'compare':
            success = self.run_compare()

        elif mode == 'csv':
            success = self.run_csv()

        else:
            self.log_step(f"Unknown mode: {mode}", "ERROR")
            return False

        # Generate and display summary
        summary = self.generate_summary()
        print("\n" + summary)

        return success


def main():
    """Main function with command-line argument parsing."""
    parser = argparse.ArgumentParser(
        description='Spotify Playlist Documentation Update Workflow',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python update_playlist_docs.py full      # Run complete workflow
  python update_playlist_docs.py fetch     # Fetch playlists only
  python update_playlist_docs.py compare   # Compare with documentation
  python update_playlist_docs.py csv       # Generate CSV output
  python update_playlist_docs.py --help    # Show this help message
        """
    )

    parser.add_argument(
        'mode',
        nargs='?',
        default='full',
        choices=['full', 'fetch', 'compare', 'csv', 'help'],
        help='Execution mode (default: full)'
    )

    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose logging'
    )

    args = parser.parse_args()

    # Handle help mode
    if args.mode == 'help':
        parser.print_help()
        return 0

    # Set up logging level
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    # Run workflow
    try:
        manager = PlaylistWorkflowManager()
        success = manager.run_workflow(args.mode)

        if success:
            print(f"\n🎵 Playlist documentation update ({args.mode} mode) completed successfully!")
            return 0
        else:
            print(f"\n❌ Playlist documentation update ({args.mode} mode) failed!")
            return 1

    except KeyboardInterrupt:
        print("\n\n⚠️  Workflow interrupted by user")
        return 130
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        return 1


if __name__ == '__main__':
    exit_code = main()
    sys.exit(exit_code)