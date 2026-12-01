-- @Block
-- Import Data --

-- Shockingly difficult to import a .csv file
-- Used Python to format data and then import

-- Tried this after creating the table (but failed):
-- SET GLOBAL local_infile = 1;

-- LOAD DATA LOCAL INFILE
-- "spotify_data.csv"
-- INTO TABLE spotify_data
-- COLUMNS TERMINATED BY ','
-- LINES TERMINATED BY '\n';

-- @Block
-- Create 'artsts' Tables --

CREATE TABLE artists (
    artist_id INT PRIMARY KEY AUTO_INCREMENT,
    artist_name TEXT
    -- UNIQUE (artist)
);

-- @Block
-- Create 'sung_by' Tables --

CREATE TABLE sung_by (

    track_id INT,
    artist_id INT,
    FOREIGN KEY (track_id) REFERENCES tracks(track_id),
    FOREIGN KEY (artist_id) REFERENCES artists(artist_id)
);

-- @Block

SHOW TABLES;

-- @Block
-- Size of Dataset --

-- NOTE: UNSURE HOW TO MERGE OUTPUTS (JOIN SEEMS TO BE VERY SLOW)

SELECT
    COUNT(t.track_id) AS total_tracks,
    COUNT(DISTINCT t.track_genre) AS total_genres
FROM tracks t;

SELECT
    COUNT(a.artist_name) AS total_artists
FROM artists a;

-- @Block
-- Highest Rated Albums --

SELECT 
    album_name,
    AVG(popularity) AS avg_popularity
FROM tracks
GROUP BY album_name
ORDER BY avg_popularity DESC
LIMIT 10;

-- @Block
-- Highest Rated Artists --

SELECT
    a.artist_name,
    AVG(popularity) AS avg_popularity,
    COUNT(t.track_id) AS num_songs
FROM sung_by sb
JOIN artists a ON sb.artist_id = a.artist_id
JOIN tracks t ON sb.track_id = t.track_id
GROUP BY a.artist_name
ORDER BY avg_popularity DESC
LIMIT 10;

-- @Block
-- Seeing All Tracks from a Specific Artist --

SELECT
    t.track_name,
    t.album_name,
    t.popularity
FROM sung_by sb
JOIN artists a ON sb.artist_id = a.artist_id
JOIN tracks t ON sb.track_id = t.track_id
WHERE a.artist_name = "Harry Styles"
LIMIT 10;

-- @Block
-- Highest Rated Genres --

SELECT 
    track_genre,
    AVG(popularity) AS avg_popularity
FROM tracks
GROUP BY track_genre
ORDER BY avg_popularity DESC
LIMIT 10;

-- @Block
-- Fudging a Graph of Energy vs. Danceability --

SELECT 
    danceability_bins, 
    COUNT(*),
    AVG(energy) AS avg_energy,
    REPEAT('x', AVG(energy) / 0.05) AS popularity_height
FROM (
    SELECT *,
        (CASE 
            WHEN t.danceability <= 0.2 THEN '0.2'
            WHEN t.danceability <= 0.4 THEN '0.4'
            WHEN t.danceability <= 0.6 THEN '0.6'
            WHEN t.danceability <= 0.8 THEN '0.8'
            WHEN t.danceability <= 1.0 THEN '1.0'
        END) AS danceability_bins
    FROM tracks t
) AS T
GROUP BY danceability_bins
ORDER BY danceability_bins;

-- @Block
-- 2nd Attempt at Graph --

SELECT 
    danceability_bins, 
    COUNT(*),
    ROUND(AVG(energy), 2) AS avg_energy,
    REPEAT('x', AVG(energy) / 0.05) AS popularity_height
FROM (
    SELECT
        *,
        FLOOR(danceability / 0.05) AS danceability_bins
    FROM tracks t
) AS T
GROUP BY danceability_bins
ORDER BY danceability_bins;

-- @Block
-- Reset --

-- DROP TABLE sung_by;
-- DROP TABLE tracks;
-- DROP TABLE artists;