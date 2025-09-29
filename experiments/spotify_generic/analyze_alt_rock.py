#!/usr/bin/env python3
"""
Script to analyze the 'Alt rock' playlist and suggest better categorization
"""

import os
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
import json
from collections import defaultdict, Counter
import re
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Spotify API credentials from .env file
SPOTIFY_CLIENT_ID = os.getenv('SPOTIFY_CLIENT_ID')
SPOTIFY_CLIENT_SECRET = os.getenv('SPOTIFY_CLIENT_SECRET')

# Alt rock playlist ID (extracted from the link in playlist_organization.md)
ALT_ROCK_PLAYLIST_ID = '3UCVmRb9ioTI11XJt7WTdX'

def get_spotify_client():
    """Initialize Spotify client with client credentials (no user auth needed)"""
    client_credentials_manager = SpotifyClientCredentials(
        client_id=SPOTIFY_CLIENT_ID,
        client_secret=SPOTIFY_CLIENT_SECRET
    )
    return spotipy.Spotify(client_credentials_manager=client_credentials_manager)

def get_playlist_tracks(sp, playlist_id):
    """Get all tracks from a playlist"""
    tracks = []
    offset = 0
    limit = 100

    while True:
        response = sp.playlist_tracks(
            playlist_id,
            offset=offset,
            limit=limit,
            fields='items(track(id,name,artists,album,popularity)),total'
        )

        if not response['items']:
            break

        tracks.extend(response['items'])
        offset += limit

        if len(response['items']) < limit:
            break

    return tracks

def analyze_tracks_by_artist(tracks):
    """Analyze tracks grouped by artist"""
    artist_tracks = defaultdict(list)

    for item in tracks:
        track = item['track']
        if track:
            artist_name = track['artists'][0]['name'] if track['artists'] else 'Unknown'
            artist_tracks[artist_name].append({
                'name': track['name'],
                'id': track['id'],
                'popularity': track.get('popularity', 0),
                'album': track['album']['name'] if track['album'] else 'Unknown'
            })

    return artist_tracks

def suggest_categorization(artist_tracks):
    """Suggest categorization based on reorganization notes"""

    # Define categorization rules based on reorganization_notes.md
    categories = {
        'Jangle Pop': {
            'keywords': ['r.e.m', 'the smiths', 'the byrds', 'real estate', 'belle and sebastian'],
            'description': 'Bright, chiming, melodic guitars; upbeat with a 60s-inspired feel'
        },
        'Post-Punk Revival': {
            'keywords': ['the strokes', 'arctic monkeys', 'interpol', 'franz ferdinand', 'the killers'],
            'description': 'High-energy, jagged rhythms, dark aesthetics, spiky guitars'
        },
        'Lo-Fi / Slacker Rock': {
            'keywords': ['mac demarco', 'pavement', 'sebadoh', 'guided by voices'],
            'description': 'Raw, unfiltered, apathetic; low production quality'
        },
        'Emo (Midwest Emo)': {
            'keywords': ['american football', 'capn jazz', 'the promise ring', 'sunny day real estate'],
            'description': 'Intricate guitars, shifting dynamics, emotionally raw vocals'
        },
        'Garage Rock Revival': {
            'keywords': ['the white stripes', 'the hives', 'yeah yeah yeahs', 'the black keys'],
            'description': 'Loud, raw, primal energy; fuzzed-out guitars'
        },
        'Post-Rock': {
            'keywords': ['explosions in the sky', 'mogwai', 'godspeed you! black emperor', 'sigur rós'],
            'description': 'Instrumental, atmospheric, exploring textures and dynamics'
        },
        'Dream Pop': {
            'keywords': ['beach house', 'cocteau twins', 'cigarettes after sex', 'washed out'],
            'description': 'Lush, ethereal, dreamy soundscapes; relaxed tempo'
        },
        'Shoegaze': {
            'keywords': ['my bloody valentine', 'slowdive', 'ride', 'lush'],
            'description': 'Dense, swirling guitars with effects; atmospheric wall of sound'
        }
    }

    suggestions = defaultdict(list)

    for artist, tracks in artist_tracks.items():
        artist_lower = artist.lower()
        categorized = False

        for category, rules in categories.items():
            for keyword in rules['keywords']:
                if keyword.lower() in artist_lower:
                    suggestions[category].extend([{
                        'artist': artist,
                        'tracks': tracks,
                        'reason': f"Artist matches {category} characteristics"
                    }])
                    categorized = True
                    break
            if categorized:
                break

        # If not categorized by specific artist matches, try to categorize by track names
        if not categorized:
            for track in tracks:
                track_name_lower = track['name'].lower()

                # Look for shoegaze indicators
                if any(word in track_name_lower for word in ['dreamy', 'haze', 'wall', 'noise', 'swirl']):
                    if not any(s['artist'] == artist for s in suggestions['Shoegaze']):
                        suggestions['Shoegaze'].append({
                            'artist': artist,
                            'tracks': [track],
                            'reason': f"Track name suggests Shoegaze characteristics: {track['name']}"
                        })

                # Look for post-punk indicators
                elif any(word in track_name_lower for word in ['post', 'angular', 'jagged', 'spiky']):
                    if not any(s['artist'] == artist for s in suggestions['Post-Punk Revival']):
                        suggestions['Post-Punk Revival'].append({
                            'artist': artist,
                            'tracks': [track],
                            'reason': f"Track name suggests Post-Punk characteristics: {track['name']}"
                        })

    return suggestions, categories

def generate_report(artist_tracks, suggestions, categories):
    """Generate a comprehensive analysis report"""

    report = []
    report.append("# Alt Rock Playlist Analysis Report")
    report.append("")

    # Overall statistics
    total_tracks = sum(len(tracks) for tracks in artist_tracks.values())
    total_artists = len(artist_tracks)

    report.append(f"## Overview")
    report.append(f"- Total tracks: {total_tracks}")
    report.append(f"- Total artists: {total_artists}")
    report.append("")

    # Top artists by track count
    report.append("## Top Artists by Track Count")
    top_artists = sorted(artist_tracks.items(), key=lambda x: len(x[1]), reverse=True)[:20]

    for artist, tracks in top_artists:
        track_count = len(tracks)
        avg_popularity = sum(track['popularity'] for track in tracks) / track_count
        report.append(f"- **{artist}**: {track_count} tracks (avg popularity: {avg_popularity:.1f})")
    report.append("")

    # Categorization suggestions
    report.append("## Categorization Suggestions")
    report.append("")

    for category, items in suggestions.items():
        if items:
            report.append(f"### {category}")
            report.append(f"*{categories[category]['description']}")
            report.append("")

            for item in items:
                artist = item['artist']
                track_count = len(item['tracks'])
                track_names = [t['name'] for t in item['tracks'][:5]]  # Show first 5 tracks
                reason = item['reason']

                report.append(f"- **{artist}** ({track_count} tracks)")
                report.append(f"  - Reason: {reason}")
                report.append(f"  - Sample tracks: {', '.join(track_names)}")
                if track_count > 5:
                    report.append(f"  - ... and {track_count - 5} more tracks")
                report.append("")

    # Artists that couldn't be categorized
    categorized_artists = set()
    for items in suggestions.values():
        for item in items:
            categorized_artists.add(item['artist'])

    uncategorized_artists = set(artist_tracks.keys()) - categorized_artists

    if uncategorized_artists:
        report.append("## Artists Needing Manual Review")
        report.append("")

        for artist in sorted(uncategorized_artists):
            tracks = artist_tracks[artist]
            track_names = [t['name'] for t in tracks[:3]]
            report.append(f"- **{artist}** ({len(tracks)} tracks): {', '.join(track_names)}")

    return "\n".join(report)

def main():
    """Main function"""
    try:
        # Initialize Spotify client
        sp = get_spotify_client()

        print("Fetching tracks from Alt Rock playlist...")
        tracks = get_playlist_tracks(sp, ALT_ROCK_PLAYLIST_ID)

        print(f"Retrieved {len(tracks)} tracks")

        # Filter out None tracks
        valid_tracks = [t for t in tracks if t['track']]
        print(f"Valid tracks: {len(valid_tracks)}")

        # Analyze by artist
        artist_tracks = analyze_tracks_by_artist(valid_tracks)

        # Generate suggestions
        suggestions, categories = suggest_categorization(artist_tracks)

        # Generate report
        report = generate_report(artist_tracks, suggestions, categories)

        # Save report
        with open('alt_rock_analysis.md', 'w', encoding='utf-8') as f:
            f.write(report)

        print("Analysis complete! Report saved to 'alt_rock_analysis.md'")
        print("\nSummary:")
        for category, items in suggestions.items():
            if items:
                print(f"- {category}: {len(items)} artists")

    except Exception as e:
        print(f"Error: {e}")
        print("Make sure your Spotify API credentials are set up correctly in the .env file")

if __name__ == "__main__":
    main()