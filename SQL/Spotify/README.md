SQL Project No. 2: Analysing Spotify Data

**Tutorial**: https://www.geeksforgeeks.org/sql/music-store-data-analysis-using-sql/

CSV Downloaded from: https://www.kaggle.com/datasets/maharshipandya/-spotify-tracks-dataset?resource=download 

## Project Summary

 Using the Spotify database from Kaggle, we shall create 3 tables for (a) tracks and their properties, (b) artists, and (c) to link which artist sang each track. We shall use SQL queries with `JOIN .. ON ...` to extract different statistics.

## New Concepts

- Importing CSV’s using Python

## New Libraries (Python)

- `mysql.connector`
- `sqlalchemy`

## New Python Terminology

- `cnx = mysql.connector.connect()` creates an SQL connection
- `cnx.cursor()` creates a cursor, in which you can input queries to run in SQL

## New MySQL Terminology

- `AUTO_INCREMENT`
- `FOREIGN KEY` allows for links between tables - specifically to the `PRIMARY KEY` of another
- `REPEAT(txt, n)` will repeat string `txt` `n` times