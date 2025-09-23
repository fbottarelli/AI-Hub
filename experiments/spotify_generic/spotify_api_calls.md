# Useful Spotify API Calls

This document outlines a collection of useful Spotify API endpoints for managing playlists and analyzing tracks.

---

## Authentication

All API calls require an OAuth 2.0 access token. The required "scopes" (permissions) depend on the action you want to perform.

*   **Reading public playlists:** `playlist-read-private`
*   **Modifying public playlists:** `playlist-modify-public`
*   **Modifying private playlists:** `playlist-modify-private`

---

## Playlist Management

### 1. Get a User's Playlists
- **Description:** Retrieves a list of playlists owned or followed by a specific user.
- **Endpoint:** `GET /v1/users/{user_id}/playlists`
- **Example:**
  ```bash
  curl -H "Authorization: Bearer YOUR_ACCESS_TOKEN" "https://api.spotify.com/v1/users/canny891/playlists"
  ```

### 2. Get a Specific Playlist
- **Description:** Retrieves the full details of a single playlist.
- **Endpoint:** `GET /v1/playlists/{playlist_id}`
- **Example:**
  ```bash
  curl -H "Authorization: Bearer YOUR_ACCESS_TOKEN" "https://api.spotify.com/v1/playlists/37i9dQZF1DXcBWIGoYBM5M"
  ```

### 3. Get Tracks in a Playlist
- **Description:** Get full details of the tracks of a playlist.
- **Endpoint:** `GET /v1/playlists/{playlist_id}/tracks`
- **Example:**
  ```bash
  curl -H "Authorization: Bearer YOUR_ACCESS_TOKEN" "https://api.spotify.com/v1/playlists/37i9dQZF1DXcBWIGoYBM5M/tracks"
  ```

### 4. Create a New Playlist
- **Description:** Creates a new, empty playlist for a user.
- **Endpoint:** `POST /v1/users/{user_id}/playlists`
- **Example:**
  ```bash
  curl -X "POST" "https://api.spotify.com/v1/users/canny891/playlists" \
       -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
       -H "Content-Type: application/json" \
       --data '{"name":"New Awesome Playlist","description":"My new favorite songs","public":true}'
  ```

### 5. Add Tracks to a Playlist
- **Description:** Adds one or more tracks to a playlist.
- **Endpoint:** `POST /v1/playlists/{playlist_id}/tracks`
- **Example:**
  ```bash
  curl -X "POST" "https://api.spotify.com/v1/playlists/YOUR_PLAYLIST_ID/tracks" \
       -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
       -H "Content-Type: application/json" \
       --data '{"uris":["spotify:track:4iV5W9uYEdYUVa79Axb7Rh","spotify:track:1301WleyT98MSxVHPZCA6M"]}'
  ```

### 6. Remove Tracks from a Playlist
- **Description:** Removes one or more tracks from a playlist.
- **Endpoint:** `DELETE /v1/playlists/{playlist_id}/tracks`
- **Example:**
  ```bash
  curl -X "DELETE" "https://api.spotify.com/v1/playlists/YOUR_PLAYLIST_ID/tracks" \
       -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
       -H "Content-Type: application/json" \
       --data '{"tracks":[{"uri":"spotify:track:4iV5W9uYEdYUVa79Axb7Rh"}]}'
  ```

---

## Track Analysis

### 1. Get Audio Features for a Track
- **Description:** Get audio feature information for a single track identified by its unique Spotify ID. This is incredibly useful for analysis, as it provides data like `danceability`, `energy`, `valence` (a measure of musical positiveness), and `tempo`.
- **Endpoint:** `GET /v1/audio-features/{id}`
- **Example:**
  ```bash
  curl -H "Authorization: Bearer YOUR_ACCESS_TOKEN" "https://api.spotify.com/v1/audio-features/06AKEBrKUckW0KREUWRnvT"
  ```

### 2. Get Audio Features for Several Tracks
- **Description:** Get audio feature information for multiple tracks based on their Spotify IDs.
- **Endpoint:** `GET /v1/audio-features`
- **Example:**
  ```bash
  curl -H "Authorization: Bearer YOUR_ACCESS_TOKEN" "https://api.spotify.com/v1/audio-features?ids=7ouMYWpwJ422jRcDASZB7P,4VqPOruhp5EdPBeR92t6lQ,2takcwOaAZWiXQbyfStYCi"
  ```
