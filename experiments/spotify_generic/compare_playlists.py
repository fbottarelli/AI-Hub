#!/usr/bin/env python3
"""
Spotify Playlist Comparison Tool

This script compares playlist data from two sources:
1. JSON files created by fetch_playlists.py (current API data)
2. playlist_organization.md (existing documentation)

It identifies changes, generates reports, and provides suggestions for updates.

Features:
- Compares playlists between API data and markdown documentation
- Identifies new, removed, and changed playlists
- Generates detailed comparison reports
- Saves results in both JSON and human-readable formats
- Includes statistics and reorganization suggestions
"""

import os
import json
import re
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


class PlaylistComparator:
    """Class to handle playlist comparison operations."""

    def __init__(self, json_dir: str = 'data', markdown_file: str = 'playlist_organization.md'):
        """
        Initialize the comparator.

        Args:
            json_dir: Directory containing JSON files from fetch_playlists.py
            markdown_file: Path to the playlist organization markdown file
        """
        self.json_dir = json_dir
        self.markdown_file = markdown_file
        self.api_playlists = []
        self.markdown_playlists = []

    def load_api_data(self) -> List[Dict[str, Any]]:
        """
        Load playlist data from JSON files created by fetch_playlists.py.

        Returns:
            List of playlist dictionaries from the most recent JSON file
        """
        json_pattern = os.path.join(self.json_dir, 'spotify_playlists_*.json')

        # Find all JSON files
        json_files = glob.glob(json_pattern)
        if not json_files:
            logger.warning(f"No JSON files found in {self.json_dir}. Run fetch_playlists.py first.")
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

    def load_markdown_data(self) -> List[Dict[str, Any]]:
        """
        Parse playlist data from the markdown organization file.

        Returns:
            List of playlist dictionaries extracted from markdown
        """
        if not os.path.exists(self.markdown_file):
            logger.error(f"Markdown file not found: {self.markdown_file}")
            raise FileNotFoundError(f"Markdown file not found: {self.markdown_file}")

        logger.info(f"Loading markdown data from: {self.markdown_file}")

        try:
            with open(self.markdown_file, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception as e:
            logger.error(f"Error reading markdown file: {e}")
            raise

        # Parse markdown table
        self.markdown_playlists = self._parse_markdown_table(content)
        logger.info(f"Loaded {len(self.markdown_playlists)} playlists from markdown")

        return self.markdown_playlists

    def _parse_markdown_table(self, content: str) -> List[Dict[str, Any]]:
        """
        Parse the markdown table to extract playlist information.

        Args:
            content: Raw markdown content

        Returns:
            List of playlist dictionaries
        """
        playlists = []

        # Find the table section (between the header and the analysis section)
        table_pattern = r'\| Playlist Name \| Track Count \| Link \| Type \| Subtype \|\n\| :--- \| :--- \| :--- \| :--- \| :--- \|\n(.*?)\n---\n## General Analysis'
        table_match = re.search(table_pattern, content, re.DOTALL)

        if not table_match:
            logger.warning("Could not find playlist table in markdown file")
            return playlists

        table_content = table_match.group(1)

        # Parse each row
        for line in table_content.strip().split('\n'):
            if not line.strip() or line.startswith('| ---'):
                continue

            # Extract data from markdown table row
            # Format: | Playlist Name | Track Count | Link | Type | Subtype |
            row_pattern = r'\| (.+?) \| (\d+) \| \[Link\]\((.+?)\) \| (.+?) \| (.+?) \|'
            match = re.match(row_pattern, line)

            if match:
                playlist_name, track_count, link, playlist_type, subtype = match.groups()

                # Extract playlist ID from Spotify URL
                playlist_id = self._extract_playlist_id_from_url(link)

                playlists.append({
                    'name': playlist_name.strip(),
                    'track_count': int(track_count),
                    'spotify_url': link,
                    'playlist_id': playlist_id,
                    'type': playlist_type.strip(),
                    'subtype': subtype.strip() if subtype else ''
                })

        return playlists

    def _extract_playlist_id_from_url(self, url: str) -> Optional[str]:
        """
        Extract playlist ID from Spotify URL.

        Args:
            url: Spotify playlist URL

        Returns:
            Playlist ID or None if not found
        """
        # Pattern to match Spotify playlist URLs
        pattern = r'spotify\.com/playlist/([a-zA-Z0-9]+)'
        match = re.search(pattern, url)

        return match.group(1) if match else None

    def compare_playlists(self) -> Dict[str, Any]:
        """
        Compare API data with markdown data to identify changes.

        Returns:
            Dictionary containing comparison results
        """
        if not self.api_playlists:
            self.load_api_data()
        if not self.markdown_playlists:
            self.load_markdown_data()

        comparison = {
            'metadata': {
                'comparison_date': datetime.utcnow().isoformat() + 'Z',
                'api_playlist_count': len(self.api_playlists),
                'markdown_playlist_count': len(self.markdown_playlists)
            },
            'new_playlists': [],
            'removed_playlists': [],
            'changed_playlists': [],
            'unchanged_playlists': []
        }

        # Create lookup dictionaries for easier comparison
        api_by_id = {p['id']: p for p in self.api_playlists}
        api_by_name = {p['name']: p for p in self.api_playlists}
        markdown_by_id = {}

        for p in self.markdown_playlists:
            if p['playlist_id']:
                markdown_by_id[p['playlist_id']] = p

        # Find new and changed playlists
        for api_playlist in self.api_playlists:
            playlist_id = api_playlist['id']
            api_name = api_playlist['name']

            if playlist_id in markdown_by_id:
                # Playlist exists in both - check for changes
                markdown_playlist = markdown_by_id[playlist_id]

                if self._has_playlist_changed(api_playlist, markdown_playlist):
                    comparison['changed_playlists'].append({
                        'api_data': api_playlist,
                        'markdown_data': markdown_playlist,
                        'changes': self._get_playlist_changes(api_playlist, markdown_playlist)
                    })
                else:
                    comparison['unchanged_playlists'].append({
                        'api_data': api_playlist,
                        'markdown_data': markdown_playlist
                    })
            else:
                # Check if it might be the same playlist with a name change
                name_match = None
                for markdown_playlist in self.markdown_playlists:
                    if (markdown_playlist['name'] == api_name and
                        markdown_playlist['track_count'] == api_playlist['track_count']):
                        name_match = markdown_playlist
                        break

                if name_match:
                    # Likely the same playlist with ID change or URL format change
                    comparison['changed_playlists'].append({
                        'api_data': api_playlist,
                        'markdown_data': name_match,
                        'changes': ['Playlist ID changed or URL format changed']
                    })
                else:
                    # Truly new playlist
                    comparison['new_playlists'].append(api_playlist)

        # Find removed playlists
        api_ids = set(api_by_id.keys())
        markdown_ids = set(markdown_by_id.keys())

        for playlist_id in markdown_ids - api_ids:
            removed_playlist = markdown_by_id[playlist_id]
            comparison['removed_playlists'].append(removed_playlist)

        return comparison

    def _has_playlist_changed(self, api_playlist: Dict[str, Any],
                            markdown_playlist: Dict[str, Any]) -> bool:
        """
        Check if a playlist has changed between API and markdown data.

        Args:
            api_playlist: Playlist data from API
            markdown_playlist: Playlist data from markdown

        Returns:
            True if playlist has changed
        """
        changes = []

        # Compare track counts
        if api_playlist['track_count'] != markdown_playlist['track_count']:
            changes.append('track_count')

        # Compare names
        if api_playlist['name'] != markdown_playlist['name']:
            changes.append('name')

        # Compare descriptions (if available in markdown)
        if api_playlist['description'] and markdown_playlist.get('description'):
            if api_playlist['description'] != markdown_playlist['description']:
                changes.append('description')

        return len(changes) > 0

    def _get_playlist_changes(self, api_playlist: Dict[str, Any],
                            markdown_playlist: Dict[str, Any]) -> List[str]:
        """
        Get detailed list of changes for a playlist.

        Args:
            api_playlist: Playlist data from API
            markdown_playlist: Playlist data from markdown

        Returns:
            List of change descriptions
        """
        changes = []

        if api_playlist['track_count'] != markdown_playlist['track_count']:
            changes.append(
                f"Track count: {markdown_playlist['track_count']} → {api_playlist['track_count']}"
            )

        if api_playlist['name'] != markdown_playlist['name']:
            changes.append(
                f"Name: '{markdown_playlist['name']}' → '{api_playlist['name']}'"
            )

        return changes

    def generate_statistics(self, comparison: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate statistics about the comparison.

        Args:
            comparison: Comparison results dictionary

        Returns:
            Dictionary containing statistics
        """
        stats = {
            'total_api_playlists': comparison['metadata']['api_playlist_count'],
            'total_markdown_playlists': comparison['metadata']['markdown_playlist_count'],
            'new_playlists': len(comparison['new_playlists']),
            'removed_playlists': len(comparison['removed_playlists']),
            'changed_playlists': len(comparison['changed_playlists']),
            'unchanged_playlists': len(comparison['unchanged_playlists'])
        }

        # Calculate percentages
        if stats['total_markdown_playlists'] > 0:
            stats['removed_percentage'] = (stats['removed_playlists'] / stats['total_markdown_playlists']) * 100
            stats['changed_percentage'] = (stats['changed_playlists'] / stats['total_markdown_playlists']) * 100
            stats['unchanged_percentage'] = (stats['unchanged_playlists'] / stats['total_markdown_playlists']) * 100

        # Track count changes
        total_api_tracks = sum(p['track_count'] for p in self.api_playlists)
        total_markdown_tracks = sum(p['track_count'] for p in self.markdown_playlists)

        stats['total_api_tracks'] = total_api_tracks
        stats['total_markdown_tracks'] = total_markdown_tracks
        stats['track_difference'] = total_api_tracks - total_markdown_tracks

        return stats

    def generate_suggestions(self, comparison: Dict[str, Any], stats: Dict[str, Any]) -> List[str]:
        """
        Generate suggestions for updating the playlist organization.

        Args:
            comparison: Comparison results dictionary
            stats: Statistics dictionary

        Returns:
            List of suggestion strings
        """
        suggestions = []

        # New playlists suggestions
        if comparison['new_playlists']:
            suggestions.append(f"Add {len(comparison['new_playlists'])} new playlists to the markdown file:")
            for playlist in comparison['new_playlists'][:10]:  # Show first 10
                suggestions.append(f"  - {playlist['name']} ({playlist['track_count']} tracks)")
            if len(comparison['new_playlists']) > 10:
                suggestions.append(f"  ... and {len(comparison['new_playlists']) - 10} more")

        # Removed playlists suggestions
        if comparison['removed_playlists']:
            suggestions.append(f"\nReview {len(comparison['removed_playlists'])} removed playlists:")
            for playlist in comparison['removed_playlists'][:10]:  # Show first 10
                suggestions.append(f"  - {playlist['name']} (was {playlist['track_count']} tracks)")
            if len(comparison['removed_playlists']) > 10:
                suggestions.append(f"  ... and {len(comparison['removed_playlists']) - 10} more")

        # Changed playlists suggestions
        if comparison['changed_playlists']:
            suggestions.append(f"\nUpdate {len(comparison['changed_playlists'])} changed playlists:")
            for change in comparison['changed_playlists'][:10]:  # Show first 10
                playlist = change['api_data']
                changes = change['changes']
                suggestions.append(f"  - {playlist['name']}: {', '.join(changes)}")
            if len(comparison['changed_playlists']) > 10:
                suggestions.append(f"  ... and {len(comparison['changed_playlists']) - 10} more")

        # General suggestions based on statistics
        if stats['removed_percentage'] > 20:
            suggestions.append("\n⚠️  High number of removed playlists detected. Consider if these playlists were deleted or renamed.")

        if stats['track_difference'] > 100:
            suggestions.append(f"\n📊 Significant track count difference ({stats['track_difference']:,} tracks). This might indicate major playlist changes.")

        if stats['new_playlists'] > 20:
            suggestions.append("\n🎵 Many new playlists detected. Consider organizing them by genre or mood in your markdown file.")

        return suggestions

    def save_comparison_json(self, comparison: Dict[str, Any], stats: Dict[str, Any],
                           output_dir: str = 'comparison_results') -> str:
        """
        Save comparison results to JSON file.

        Args:
            comparison: Comparison results dictionary
            stats: Statistics dictionary
            output_dir: Directory to save the file

        Returns:
            Path to the saved file
        """
        # Create output directory if it doesn't exist
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)

        # Create timestamped filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'playlist_comparison_{timestamp}.json'
        filepath = output_path / filename

        # Prepare data structure
        data = {
            'comparison': comparison,
            'statistics': stats,
            'suggestions': self.generate_suggestions(comparison, stats)
        }

        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            logger.info(f"Comparison data saved to {filepath}")
            return str(filepath)
        except Exception as e:
            logger.error(f"Error saving comparison data: {e}")
            raise

    def save_comparison_markdown(self, comparison: Dict[str, Any], stats: Dict[str, Any],
                               output_dir: str = 'comparison_results') -> str:
        """
        Save comparison results to human-readable markdown file.

        Args:
            comparison: Comparison results dictionary
            stats: Statistics dictionary
            output_dir: Directory to save the file

        Returns:
            Path to the saved file
        """
        # Create output directory if it doesn't exist
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)

        # Create timestamped filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'playlist_comparison_{timestamp}.md'
        filepath = output_path / filename

        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write("# Spotify Playlist Comparison Report\n\n")
                f.write(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")

                # Statistics section
                f.write("## Statistics\n\n")
                f.write(f"- **API Playlists:** {stats['total_api_playlists']:,}\n")
                f.write(f"- **Markdown Playlists:** {stats['total_markdown_playlists']:,}\n")
                f.write(f"- **New Playlists:** {stats['new_playlists']}\n")
                f.write(f"- **Removed Playlists:** {stats['removed_playlists']}\n")
                f.write(f"- **Changed Playlists:** {stats['changed_playlists']}\n")
                f.write(f"- **Unchanged Playlists:** {stats['unchanged_playlists']}\n")
                f.write(f"- **Total API Tracks:** {stats['total_api_tracks']:,}\n")
                f.write(f"- **Total Markdown Tracks:** {stats['total_markdown_tracks']:,}\n")
                f.write(f"- **Track Difference:** {stats['track_difference']:+,}\n\n")

                # New playlists section
                if comparison['new_playlists']:
                    f.write("## New Playlists\n\n")
                    f.write("These playlists exist in the API data but not in the markdown file:\n\n")
                    f.write("| Playlist Name | Track Count | Spotify Link |\n")
                    f.write("| ------------- | ----------- | ------------ |\n")

                    for playlist in comparison['new_playlists']:
                        spotify_link = f"[{playlist['name']}]({playlist['spotify_url']})"
                        f.write(f"| {playlist['name']} | {playlist['track_count']} | {spotify_link} |\n")
                    f.write("\n")

                # Removed playlists section
                if comparison['removed_playlists']:
                    f.write("## Removed Playlists\n\n")
                    f.write("These playlists exist in the markdown file but not in the API data:\n\n")
                    f.write("| Playlist Name | Track Count | Spotify Link | Type | Subtype |\n")
                    f.write("| ------------- | ----------- | ------------ | ---- | ------- |\n")

                    for playlist in comparison['removed_playlists']:
                        spotify_link = f"[{playlist['name']}]({playlist['spotify_url']})"
                        f.write(f"| {playlist['name']} | {playlist['track_count']} | {spotify_link} | {playlist['type']} | {playlist['subtype']} |\n")
                    f.write("\n")

                # Changed playlists section
                if comparison['changed_playlists']:
                    f.write("## Changed Playlists\n\n")
                    f.write("These playlists exist in both sources but have differences:\n\n")
                    f.write("| Playlist Name | Change Type | Details |\n")
                    f.write("| ------------- | ----------- | ------- |\n")

                    for change in comparison['changed_playlists']:
                        playlist = change['api_data']
                        changes = change['changes']
                        f.write(f"| {playlist['name']} | {changes[0]} | {', '.join(changes)} |\n")
                    f.write("\n")

                # Suggestions section
                suggestions = self.generate_suggestions(comparison, stats)
                if suggestions:
                    f.write("## Recommendations\n\n")
                    for suggestion in suggestions:
                        f.write(f"{suggestion}\n")
                    f.write("\n")

            logger.info(f"Comparison report saved to {filepath}")
            return str(filepath)

        except Exception as e:
            logger.error(f"Error saving comparison report: {e}")
            raise


def main():
    """Main function to run the playlist comparison."""
    try:
        # Initialize comparator
        comparator = PlaylistComparator()

        # Load and compare data
        logger.info("Starting playlist comparison...")
        comparison = comparator.compare_playlists()

        if not comparison['new_playlists'] and not comparison['removed_playlists'] and not comparison['changed_playlists']:
            logger.info("No changes detected between API data and markdown file.")
            print("\n✅ No changes detected! Your playlist documentation is up to date.")
            return

        # Generate statistics and suggestions
        stats = comparator.generate_statistics(comparison)

        # Save results
        json_file = comparator.save_comparison_json(comparison, stats)
        markdown_file = comparator.save_comparison_markdown(comparison, stats)

        # Print summary
        print("\n=== Playlist Comparison Summary ===")
        print(f"API Playlists: {stats['total_api_playlists']:,}")
        print(f"Markdown Playlists: {stats['total_markdown_playlists']:,}")
        print(f"New Playlists: {stats['new_playlists']}")
        print(f"Removed Playlists: {stats['removed_playlists']}")
        print(f"Changed Playlists: {stats['changed_playlists']}")
        print(f"Unchanged Playlists: {stats['unchanged_playlists']}")
        print(f"Track Difference: {stats['track_difference']:+,}")
        print(f"\nResults saved to:")
        print(f"  JSON: {json_file}")
        print(f"  Markdown: {markdown_file}")

        if stats['new_playlists'] > 0 or stats['removed_playlists'] > 0:
            print("\n🔄 Your playlist documentation needs updating!")
            print("\n📋 Review the comparison report for detailed changes and recommendations.")
    except Exception as e:
        logger.error(f"Comparison failed: {e}")
        print(f"\n❌ Error: {e}")
        exit(1)


if __name__ == '__main__':
    main()