# Spotify Playlist Documentation Update Workflow

This workflow script (`update_playlist_docs.py`) orchestrates the entire playlist documentation update process by running three scripts in sequence:

1. **`fetch_playlists.py`** - Fetches current playlist data from Spotify API
2. **`compare_playlists.py`** - Compares API data with existing documentation
3. **`generate_playlist_csv.py`** - Generates CSV output and reports

## Features

- **Multiple execution modes** - Run full workflow or individual steps
- **Progress indicators** - Clear visual feedback with timestamps and status icons
- **Error handling** - Graceful handling of failures with detailed error messages
- **Dependency checking** - Validates required packages and files before execution
- **Prerequisite validation** - Ensures previous steps have been completed when needed
- **Comprehensive summaries** - Detailed reports of what was accomplished

## Usage

### Basic Commands

```bash
# Run complete workflow (default)
python update_playlist_docs.py
uv run python update_playlist_docs.py

# Run only specific steps
python update_playlist_docs.py fetch     # Fetch playlists only
python update_playlist_docs.py compare   # Compare with documentation
python update_playlist_docs.py csv       # Generate CSV output

# Show help
python update_playlist_docs.py --help
```

### Command-line Options

- `--verbose, -v` - Enable verbose logging for debugging

## Execution Modes

### Full Mode (Default)
Runs all three scripts in sequence:
1. Fetches current playlist data from Spotify API
2. Compares with existing `playlist_organization.md`
3. Generates CSV output and comparison reports

### Fetch Mode
- Runs only `fetch_playlists.py`
- Fetches current data from Spotify API
- Saves timestamped JSON file in `data/` directory
- Requires: Spotify API credentials in `.env` file

### Compare Mode
- Runs only `compare_playlists.py`
- Compares API data with `playlist_organization.md`
- Generates comparison reports in `comparison_results/` directory
- Requires: API data from previous fetch operation

### CSV Mode
- Runs only `generate_playlist_csv.py`
- Generates CSV file and summary report
- Uses latest comparison results
- Requires: Both API data and comparison results

## Prerequisites

### Required Files
- `.env` file with Spotify API credentials:
  ```
  SPOTIFY_CLIENT_ID=your_client_id
  SPOTIFY_CLIENT_SECRET=your_client_secret
  ```
- `playlist_organization.md` (for comparison mode)

### Dependencies
- spotipy>=2.23.0
- python-dotenv>=1.0.0

Install with:
```bash
uv add -r requirements.txt
```

## Output Files

The workflow creates organized output in several directories:

### `data/` Directory
- `spotify_playlists_YYYYMMDD_HHMMSS.json` - Raw API data

### `comparison_results/` Directory
- `playlist_comparison_YYYYMMDD_HHMMSS.json` - Detailed comparison data
- `playlist_comparison_YYYYMMDD_HHMMSS.md` - Human-readable report

### `csv_output/` Directory
- `spotify_playlists_YYYYMMDD_HHMMSS.csv` - CSV export with all playlists
- `playlist_summary_YYYYMMDD_HHMMSS.txt` - Summary statistics and recommendations

## Error Handling

The workflow includes comprehensive error handling:

- **Authentication errors** - Clear messages about missing/invalid Spotify credentials
- **Missing prerequisites** - Warnings when required previous steps haven't been run
- **File not found** - Helpful messages about missing documentation files
- **Network/API errors** - Timeout handling and retry recommendations

## Example Output

```
[17:25:00] ℹ️  Starting playlist documentation update workflow (mode: full)
[17:25:00] ℹ️  Checking dependencies...
[17:25:00] ✅ Dependencies verified: spotipy, python-dotenv
[17:25:00] ℹ️  Checking prerequisites for mode: full
[17:25:00] ℹ️  Running fetch_playlists.py...
[17:25:00] ✅ fetch_playlists.py completed successfully
[17:25:01] ℹ️  Running compare_playlists.py...
[17:25:01] ✅ compare_playlists.py completed successfully
[17:25:01] ℹ️  Running generate_playlist_csv.py...
[17:25:01] ✅ generate_playlist_csv.py completed successfully

PLAYLIST DOCUMENTATION UPDATE SUMMARY
==================================================

Total execution time: 1.2s

EXECUTION STEPS:
  17:25:00 ℹ️ Starting playlist documentation update workflow (mode: full)
  17:25:00 ℹ️  Checking dependencies...
  17:25:00 ✅ Dependencies verified: spotipy, python-dotenv
  17:25:00 ℹ️  Checking prerequisites for mode: full
  17:25:00 ℹ️  Running fetch_playlists.py...
  17:25:00 ✅ fetch_playlists.py completed successfully
  17:25:01 ℹ️  Running compare_playlists.py...
  17:25:01 ✅ compare_playlists.py completed successfully
  17:25:01 ℹ️  Running generate_playlist_csv.py...
  17:25:01 ✅ generate_playlist_csv.py completed successfully

OUTPUT FILES:
  📄 Latest API data: spotify_playlists_20240929_172500.json
  📊 Latest comparison: playlist_comparison_20240929_172501.json
  📋 Latest report: playlist_comparison_20240929_172501.md
  📈 Latest CSV: spotify_playlists_20240929_172501.csv
  📋 Latest summary: playlist_summary_20240929_172501.txt

RECOMMENDATIONS:
  • Workflow completed successfully!
  • Review the generated CSV and comparison reports
  • Update your playlist_organization.md if needed

🎵 Playlist documentation update (full mode) completed successfully!
```

## Troubleshooting

### Common Issues

1. **"Valid user authentication required"**
   - Check your Spotify API credentials in `.env` file
   - Ensure you have a valid Spotify Web API application

2. **"No API data found"**
   - Run fetch mode first: `python update_playlist_docs.py fetch`
   - Check that the `data/` directory exists and contains JSON files

3. **"No comparison data found"**
   - Run compare mode first: `python update_playlist_docs.py compare`
   - Ensure previous steps completed successfully

4. **"Markdown file not found"**
   - Create or restore `playlist_organization.md`
   - The comparison will treat all playlists as new without this file

### Getting Spotify API Credentials

1. Go to [Spotify Dashboard](https://developer.spotify.com/dashboard)
2. Create a new app or select existing one
3. Copy Client ID and Client Secret to `.env` file
4. Add `http://localhost:8080/callback` as redirect URI (even if not used)

## Integration

This workflow script serves as the main entry point for updating playlist documentation. It can be:

- Run manually from command line
- Integrated into automated scripts or cron jobs
- Used as part of larger data processing pipelines
- Extended with additional validation or processing steps