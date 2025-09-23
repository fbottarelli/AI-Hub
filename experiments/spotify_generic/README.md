# Spotify Playlist Organizer

This project aims to organize my Spotify playlists using the power of AI.

## Goal

The main goal is to automatically categorize and arrange tracks in my playlists based on various criteria, leveraging an AI to understand the music and create a more personalized listening experience.

## Tasks

- Categorize and arrange tracks within playlists.
- Identify songs that could be moved to other playlists where they might fit better.

### Reorganization Strategy

The goal is not to merge or delete existing playlists. Instead, this project will focus on a gradual reorganization. Over time, songs will be moved from their current playlists to new, more specific playlists that better reflect my musical taste. The detailed notes on Indie Rock and Indie Pop subdivisions, which can be found in `reorganization_notes.md`, will serve as a guide for creating these new, better-fitting playlists.

## How it will work

The project will use the Spotify API to access my playlists and track information. An AI model will then analyze this data to perform the organization tasks.

## Tools to Explore

- [Spotify MCP (Multi-playlist Curator)](https://github.com/varunneal/spotify-mcp)

## Configuration

To connect to the Spotify API, the following credentials are required:

*   `SPOTIFY_CLIENT_ID`
*   `SPOTIFY_CLIENT_SECRET`

These credentials should be stored in a `.env` file in the root of the project. This file is excluded from version control for security reasons (see `.gitignore`).

### Example `.env` file:
```
SPOTIFY_CLIENT_ID=your_client_id
SPOTIFY_CLIENT_SECRET=your_client_secret
```
