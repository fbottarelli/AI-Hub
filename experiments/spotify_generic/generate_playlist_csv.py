#!/usr/bin/env python3
"""
Spotify Playlist CSV Generator

This script generates CSV output from playlist comparison results.
It processes the JSON files created by compare_playlists.py and creates:
1. A comprehensive CSV file with all playlist information
2. A summary report showing what changed

The script uses API data as the master source and includes all playlists
with their current status and metadata.

Features:
- Loads comparison results from JSON files
- Uses API data as master source for all playlists
- Determines playlist status (New, Updated, Removed, Unchanged)
- Infers/suggests Type and Subtype based on existing data
- Generates clean, importable CSV format
- Includes metadata about data fetching and comparison
- Creates summary report with change statistics
"""

import os
import json
import csv
import glob
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class PlaylistCSVGenerator:
    """Class to handle playlist CSV generation from comparison results."""

    def __init__(self, comparison_dir: str = 'comparison_results', data_dir: str = 'data'):
        """
        Initialize the CSV generator.

        Args:
            comparison_dir: Directory containing comparison JSON files
            data_dir: Directory containing API data JSON files
        """
        self.comparison_dir = comparison_dir
        self.data_dir = data_dir
        self.comparison_data = None
        self.api_playlists = []
        self.csv_data = []

    def load_latest_comparison(self) -> Dict[str, Any]:
        """
        Load the most recent comparison results JSON file.

        Returns:
            Dictionary containing comparison data

        Raises:
            FileNotFoundError: If no comparison files are found
        """
        json_pattern = os.path.join(self.comparison_dir, 'playlist_comparison_*.json')

        # Find all comparison JSON files
        json_files = glob.glob(json_pattern)
        if not json_files:
            raise FileNotFoundError(
                f"No comparison JSON files found in {self.comparison_dir}. "
                "Run compare_playlists.py first."
            )

        # Get the most recent file
        json_files.sort(reverse=True)
        latest_file = json_files[0]

        logger.info(f"Loading comparison data from: {latest_file}")

        try:
            with open(latest_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            self.comparison_data = data
            logger.info("Comparison data loaded successfully")

            return data

        except Exception as e:
            logger.error(f"Error loading comparison data: {e}")
            raise

    def load_api_data(self) -> List[Dict[str, Any]]:
        """
        Load the most recent API data JSON file.

        Returns:
            List of playlist dictionaries from API data
        """
        json_pattern = os.path.join(self.data_dir, 'spotify_playlists_*.json')

        # Find all API data JSON files
        json_files = glob.glob(json_pattern)
        if not json_files:
            logger.warning(f"No API data JSON files found in {self.data_dir}")
            return []

        # Get the most recent file
        json_files.sort(reverse=True)
        latest_file = json_files[0]

        logger.info(f"Loading API data from: {latest_file}")

        try:
            with open(latest_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            self.api_playlists = data.get('playlists', [])
            logger.info(f"Loaded {len(self.api_playlists)} playlists from API data")

            return self.api_playlists

        except Exception as e:
            logger.error(f"Error loading API data: {e}")
            raise

    def infer_playlist_type(self, playlist: Dict[str, Any],
                           existing_types: Dict[str, str] = None) -> str:
        """
        Infer playlist type based on playlist characteristics.

        Args:
            playlist: Playlist data dictionary
            existing_types: Dictionary of existing playlist types for consistency

        Returns:
            Suggested playlist type
        """
        name = playlist.get('name', '').lower()
        description = playlist.get('description', '').lower()

        # Check for common music genres and types in name/description
        type_keywords = {
            'rock': ['rock', 'alternative', 'indie', 'punk', 'metal', 'grunge'],
            'pop': ['pop', 'chart', 'hits', 'top 40', 'mainstream'],
            'electronic': ['electronic', 'edm', 'house', 'techno', 'dubstep', 'synth'],
            'hip hop': ['hip hop', 'rap', 'hip-hop', 'trap', 'r&b', 'urban'],
            'jazz': ['jazz', 'blues', 'swing', 'bebop'],
            'classical': ['classical', 'orchestral', 'symphony', 'chamber'],
            'folk': ['folk', 'acoustic', 'singer-songwriter', 'indie folk'],
            'country': ['country', 'bluegrass', 'americana'],
            'world': ['world', 'reggae', 'latin', 'african', 'asian'],
            'mood': ['chill', 'relax', 'party', 'workout', 'focus', 'sleep'],
            'discover': ['discover', 'new music', 'recommended', 'algorithm'],
            'favorites': ['favorites', 'liked', 'my music', 'personal']
        }

        # Check name and description for type indicators
        for playlist_type, keywords in type_keywords.items():
            for keyword in keywords:
                if keyword in name or keyword in description:
                    return playlist_type.title()

        # If no clear type found, return 'Other'
        return 'Other'

    def infer_playlist_subtype(self, playlist: Dict[str, Any],
                              existing_subtypes: Dict[str, str] = None) -> str:
        """
        Infer playlist subtype based on playlist characteristics.

        Args:
            playlist: Playlist data dictionary
            existing_subtypes: Dictionary of existing playlist subtypes for consistency

        Returns:
            Suggested playlist subtype
        """
        name = playlist.get('name', '').lower()
        description = playlist.get('description', '').lower()

        # More specific subtype detection
        subtype_keywords = {
            'indie rock': ['indie rock', 'alternative rock', 'indie alternative'],
            'classic rock': ['classic rock', '70s rock', '80s rock', 'rock classics'],
            'modern rock': ['modern rock', 'contemporary rock', 'new rock'],
            'heavy metal': ['metal', 'heavy metal', 'death metal', 'black metal'],
            'pop hits': ['pop hits', 'chart toppers', 'top hits'],
            'indie pop': ['indie pop', 'alternative pop'],
            'dance pop': ['dance pop', 'dance hits', 'club pop'],
            'house music': ['house', 'deep house', 'progressive house'],
            'techno': ['techno', 'minimal techno', 'detroit techno'],
            'hip hop hits': ['hip hop hits', 'rap hits', 'urban hits'],
            'trap music': ['trap', 'trap music', 'trap beats'],
            'smooth jazz': ['smooth jazz', 'jazz standards'],
            'classical masterpieces': ['classical masterpieces', 'greatest classical'],
            'chill vibes': ['chill', 'chillout', 'relaxing', 'ambient'],
            'workout music': ['workout', 'gym', 'fitness', 'training'],
            'focus music': ['focus', 'concentration', 'study', 'instrumental'],
            'party music': ['party', 'celebration', 'dance party'],
            'discover weekly': ['discover', 'weekly', 'algorithm', 'recommended'],
            'favorites': ['favorites', 'liked songs', 'my favorites']
        }

        # Check for specific subtype matches
        for subtype, keywords in subtype_keywords.items():
            for keyword in keywords:
                if keyword in name or keyword in description:
                    return subtype.title()

        # Return empty string if no specific subtype found
        return ''

    def determine_playlist_status(self, playlist: Dict[str, Any]) -> str:
        """
        Determine the status of a playlist based on comparison data.

        Args:
            playlist: Playlist data from API

        Returns:
            Status string: 'New', 'Updated', 'Removed', or 'Unchanged'
        """
        if not self.comparison_data:
            return 'Unknown'

        comparison = self.comparison_data.get('comparison', {})
        playlist_id = playlist.get('id')

        # Check if playlist is in new playlists
        for new_playlist in comparison.get('new_playlists', []):
            if new_playlist.get('id') == playlist_id:
                return 'New'

        # Check if playlist is in removed playlists
        for removed_playlist in comparison.get('removed_playlists', []):
            if removed_playlist.get('playlist_id') == playlist_id:
                return 'Removed'

        # Check if playlist is in changed playlists
        for changed_playlist in comparison.get('changed_playlists', []):
            if changed_playlist.get('api_data', {}).get('id') == playlist_id:
                return 'Updated'

        # Check if playlist is in unchanged playlists
        for unchanged_playlist in comparison.get('unchanged_playlists', []):
            if unchanged_playlist.get('api_data', {}).get('id') == playlist_id:
                return 'Unchanged'

        # If not found in any category, consider it new
        return 'New'

    def get_playlist_type_subtype(self, playlist: Dict[str, Any]) -> Tuple[str, str]:
        """
        Get the type and subtype for a playlist, using existing data if available.

        Args:
            playlist: Playlist data dictionary

        Returns:
            Tuple of (type, subtype)
        """
        comparison = self.comparison_data.get('comparison', {}) if self.comparison_data else {}

        # First, try to find existing type/subtype from markdown data
        for removed_playlist in comparison.get('removed_playlists', []):
            if (removed_playlist.get('playlist_id') == playlist.get('id') or
                removed_playlist.get('name') == playlist.get('name')):
                return (removed_playlist.get('type', ''), removed_playlist.get('subtype', ''))

        for unchanged_playlist in comparison.get('unchanged_playlists', []):
            markdown_data = unchanged_playlist.get('markdown_data', {})
            if (markdown_data.get('playlist_id') == playlist.get('id') or
                markdown_data.get('name') == playlist.get('name')):
                return (markdown_data.get('type', ''), markdown_data.get('subtype', ''))

        for changed_playlist in comparison.get('changed_playlists', []):
            markdown_data = changed_playlist.get('markdown_data', {})
            if (markdown_data.get('playlist_id') == playlist.get('id') or
                markdown_data.get('name') == playlist.get('name')):
                return (markdown_data.get('type', ''), markdown_data.get('subtype', ''))

        # If no existing data found, infer from playlist characteristics
        inferred_type = self.infer_playlist_type(playlist)
        inferred_subtype = self.infer_playlist_subtype(playlist)

        return (inferred_type, inferred_subtype)

    def generate_csv_data(self) -> List[Dict[str, Any]]:
        """
        Generate CSV data from API playlists with status and metadata.

        Returns:
            List of dictionaries ready for CSV output
        """
        if not self.api_playlists:
            self.load_api_data()

        csv_data = []

        for playlist in self.api_playlists:
            # Get status and type information
            status = self.determine_playlist_status(playlist)
            playlist_type, subtype = self.get_playlist_type_subtype(playlist)

            # Create CSV row
            row = {
                'Playlist Name': playlist.get('name', ''),
                'Track Count (from API)': playlist.get('track_count', 0),
                'Link (Spotify URL)': playlist.get('spotify_url', ''),
                'Type': playlist_type,
                'Subtype': subtype,
                'Status': status,
                'Description': playlist.get('description', ''),
                'Owner': playlist.get('owner', {}).get('display_name', ''),
                'Public': 'Yes' if playlist.get('public', False) else 'No',
                'Collaborative': 'Yes' if playlist.get('collaborative', False) else 'No',
                'Playlist ID': playlist.get('id', ''),
                'Snapshot ID': playlist.get('snapshot_id', '')
            }

            csv_data.append(row)

        logger.info(f"Generated CSV data for {len(csv_data)} playlists")
        return csv_data

    def save_csv_file(self, csv_data: List[Dict[str, Any]],
                     output_dir: str = 'csv_output') -> str:
        """
        Save CSV data to a timestamped file.

        Args:
            csv_data: List of dictionaries to save as CSV
            output_dir: Directory to save the file

        Returns:
            Path to the saved CSV file
        """
        # Create output directory if it doesn't exist
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)

        # Create timestamped filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'spotify_playlists_{timestamp}.csv'
        filepath = output_path / filename

        try:
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                if csv_data:
                    writer = csv.DictWriter(f, fieldnames=csv_data[0].keys())
                    writer.writeheader()
                    writer.writerows(csv_data)

            logger.info(f"CSV file saved to {filepath}")
            return str(filepath)

        except Exception as e:
            logger.error(f"Error saving CSV file: {e}")
            raise

    def generate_summary_report(self) -> str:
        """
        Generate a summary report of changes and statistics.

        Returns:
            Formatted summary report string
        """
        if not self.comparison_data:
            return "No comparison data available."

        comparison = self.comparison_data.get('comparison', {})
        statistics = self.comparison_data.get('statistics', {})

        report = []
        report.append("SPOTIFY PLAYLIST COMPARISON SUMMARY")
        report.append("=" * 50)
        report.append("")

        # Metadata
        metadata = comparison.get('metadata', {})
        report.append("COMPARISON METADATA:")
        report.append(f"  Comparison Date: {metadata.get('comparison_date', 'Unknown')}")
        report.append(f"  API Playlists: {metadata.get('api_playlist_count', 0):,}")
        report.append(f"  Markdown Playlists: {metadata.get('markdown_playlist_count', 0):,}")
        report.append("")

        # Statistics
        report.append("STATISTICS:")
        report.append(f"  New Playlists: {statistics.get('new_playlists', 0)}")
        report.append(f"  Removed Playlists: {statistics.get('removed_playlists', 0)}")
        report.append(f"  Changed Playlists: {statistics.get('changed_playlists', 0)}")
        report.append(f"  Unchanged Playlists: {statistics.get('unchanged_playlists', 0)}")
        report.append(f"  Total API Tracks: {statistics.get('total_api_tracks', 0):,}")
        report.append(f"  Total Markdown Tracks: {statistics.get('total_markdown_tracks', 0):,}")
        report.append(f"  Track Difference: {statistics.get('track_difference', 0):+,}")
        report.append("")

        # Status breakdown
        if self.csv_data:
            status_counts = {}
            for row in self.csv_data:
                status = row.get('Status', 'Unknown')
                status_counts[status] = status_counts.get(status, 0) + 1

            report.append("CURRENT CSV STATUS BREAKDOWN:")
            for status, count in status_counts.items():
                percentage = (count / len(self.csv_data)) * 100
                report.append(f"  {status}: {count} ({percentage:.1f}%)")
            report.append("")

        # Type breakdown
        if self.csv_data:
            type_counts = {}
            for row in self.csv_data:
                playlist_type = row.get('Type', 'Unknown')
                type_counts[playlist_type] = type_counts.get(playlist_type, 0) + 1

            report.append("PLAYLIST TYPES IN CSV:")
            for playlist_type, count in sorted(type_counts.items()):
                if playlist_type != 'Unknown':
                    percentage = (count / len(self.csv_data)) * 100
                    report.append(f"  {playlist_type}: {count} ({percentage:.1f}%)")
            report.append("")

        # Recommendations
        suggestions = self.comparison_data.get('suggestions', [])
        if suggestions:
            report.append("RECOMMENDATIONS:")
            for suggestion in suggestions:
                report.append(f"  • {suggestion}")
            report.append("")

        return "\n".join(report)

    def save_summary_report(self, report_text: str,
                           output_dir: str = 'csv_output') -> str:
        """
        Save summary report to a text file.

        Args:
            report_text: Summary report text to save
            output_dir: Directory to save the file

        Returns:
            Path to the saved report file
        """
        # Create output directory if it doesn't exist
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)

        # Create timestamped filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'playlist_summary_{timestamp}.txt'
        filepath = output_path / filename

        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(report_text)

            logger.info(f"Summary report saved to {filepath}")
            return str(filepath)

        except Exception as e:
            logger.error(f"Error saving summary report: {e}")
            raise


def main():
    """Main function to run the playlist CSV generation."""
    try:
        # Initialize generator
        generator = PlaylistCSVGenerator()

        # Load comparison data
        logger.info("Loading comparison results...")
        comparison_data = generator.load_latest_comparison()

        # Load API data
        logger.info("Loading API data...")
        api_data = generator.load_api_data()

        if not api_data:
            logger.warning("No API data found. CSV will be empty.")
            print("\n⚠️  Warning: No API data found. Please run fetch_playlists.py first.")
            return

        # Generate CSV data
        logger.info("Generating CSV data...")
        csv_data = generator.generate_csv_data()
        generator.csv_data = csv_data

        # Save CSV file
        csv_file = generator.save_csv_file(csv_data)

        # Generate and save summary report
        summary_report = generator.generate_summary_report()
        summary_file = generator.save_summary_report(summary_report)

        # Print results
        print("\n" + "="*60)
        print("🎵 SPOTIFY PLAYLIST CSV GENERATION COMPLETE")
        print("="*60)
        print(f"📊 Playlists processed: {len(csv_data)}")
        print(f"📄 CSV file: {csv_file}")
        print(f"📋 Summary report: {summary_file}")
        print("\n📈 SUMMARY:")
        print(summary_report)
        print("\n✅ CSV generation completed successfully!")

    except FileNotFoundError as e:
        logger.error(f"Required files not found: {e}")
        print(f"\n❌ Error: {e}")
        print("Please run the following scripts in order:")
        print("1. python fetch_playlists.py")
        print("2. python compare_playlists.py")
        print("3. python generate_playlist_csv.py")
        exit(1)
    except Exception as e:
        logger.error(f"CSV generation failed: {e}")
        print(f"\n❌ Error: {e}")
        exit(1)


if __name__ == '__main__':
    main()