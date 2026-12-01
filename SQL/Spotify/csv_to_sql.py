'''
NOTES: Want 3 databases 
 - One for tracks
 - One for artists
 - One that links them
'''

### =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-= ###

### Set Up ###

import pandas as pd
import numpy as np
# from sqlalchemy import create_engine

import mysql.connector

### =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-= ###

### SQL Formatting Functions ###

used_words = ['explicit', 'key']

def format_insert(df, table):
    ''' Formats a pandas DataFrame to be inserted into an SQL table '''

    cols = list(df.columns)
    for i in range(len(cols)):
        if cols[i].lower() in used_words:
            cols[i] = '`' + cols[i] + '`'

    command = ["INSERT INTO " + table + " (" + ', '.join(cols) + ") VALUES"]

    for i in range(len(df)):
        command.append("\t(")

        new_line = list(df.loc[i])
        new_line = ['"' + item.replace('"', '\'') + '"' if isinstance(item, str) else str(item) for item in new_line]
        command[-1] += ', '.join(new_line)

        command[-1] += '),'

    command[-1] = command[-1][:-1] + ';' # Replaces the comma ','

    return '\n'.join(command)

def conv_types(type_):
    ''' Formats datatypes to use in creating an SQL table '''

    ori_types = [str, np.int64, np.float64, np.bool]
    sql_types = ["TEXT", "INT", "FLOAT", "TEXT"]

    for i in range(len(ori_types)):
        if isinstance(type_, ori_types[i]):
            return sql_types[i]

    # RAISE AN ERROR OR PRINT SOMETHING
    return str(type(type_))

def create_table(df, table_name, id_name = False, auto_increment = False):
    ''' Generates the SQL instruction for creating a table based on a pandas DataFrame. NOTE: Doesn't have functionality for 'FOREIGN KEY' '''

    command = ['CREATE TABLE ' + table_name + ' (']

    if id_name != False:
        command.append(f'\t{id_name} INT PRIMARY KEY')

        if auto_increment:
            command[-1] += (' AUTO_INCREMENT')

    headers = df.columns
    for i in range(len(headers)):

        # Certain headers might be 'reserved words' in SQL, and must be surrounded by `
        if headers[i].lower() in used_words:
            command.append('\t`' + headers[i] + '`')
        else:
            command.append('\t' + headers[i])

        command[-1] += ' ' + conv_types(df.loc[0, headers[i]])

    command.append(');')

    for i in range(1, len(command) - 2):
        command[i] += ','

    return '\n'.join(command)


### =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-= ###

### Manipulating the Data ###

# Read in the data
df = pd.read_csv("spotify_data.csv")

# Remove tracks with incomplete information
df = df[df["artists"].notnull()]

# Reindex the tracks to remove any gaps
df = df.reset_index(drop = True)

### Create the DataFrame for Tracks ###

# Maybe leave it in???
tracks_df = df.drop(["Unnamed: 0", "artists"], axis = 1)
tracks_df = tracks_df.rename(columns = {"track_id": "track_code"})
tracks_df.to_csv("test.csv", index = False)

### Create the DataFrame for Artists ###

# NOTE: Can maybe calculate artist_genre from the mode of that artists tracks ???? !!!!

artists = []

# Stored as a semi-colon separated list
for i in range(len(df)):
    artists += df.loc[i, "artists"].split(";")

# Removes all duplicates (want a unique list)
artists = list(dict.fromkeys(artists))

artists_df = pd.DataFrame(artists, columns = ["artist_name"])
# artists_df.index.name = "artist_id"

### Create the DataFrame to Link Artists & Tracks ###
# NOTE: Using the fact that these are newly created tables -> therefore indexing is in the order they're stored here (+1)

sung_by_cols = ["track_id", "artist_id"]
sung_by = {col: [] for col in sung_by_cols}
for i in range(len(df)):
    track_artists = df.loc[i, "artists"].split(";")

    ### DOUBLE CHECK - MIGHT NEED TO FIND TO GENERALISE?
    track_id = i + 1

    for artist in track_artists:

        artist_id = artists_df.loc[artists_df["artist_name"] == artist]
        ### ASSERT ERROR FOR IF MORE THAN 1
        if len(artist_id) > 1:
            print("ERROR")

        artist_id = artist_id.index[0] + 1

        sung_by["track_id"].append(track_id)
        sung_by["artist_id"].append(artist_id)

    num_prints = 10
    if i % (len(df) // num_prints + 1) == 0:
        print(f"{(i * 100) // len(df)}% Complete")

sung_by_df = pd.DataFrame(sung_by, columns = sung_by_cols)
# sung_by_df.to_csv("test.csv", index = False)

### =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-= ###

### Executing SQL Commands ###

username = input("Enter username: ")
password = input("Enter password: ")

cnx = mysql.connector.connect(
    username = username,
    password = password,
    host = 'localhost',
)

cur = cnx.cursor(buffered = True)

commands = [
    "USE spotify_global;"
]

# Creates the 'tracks' TABLE object
# commands.append(create_table(tracks_df, "tracks", "track_id", True))
# commands.append(format_insert(tracks_df, "tracks"))

# Adds to the 'artists' TABLE object (created in .sql file)
# commands.append(format_insert(artists_df, "artists"))

# Adds to the 'sung_by' TABLE object (created in .sql file)
# commands.append(format_insert(sung_by_df, "sung_by"))

for command in commands:
    print(command.split('\n')[0])
    cur.execute(command)

    # Print results for queries with outputs
    if command[:6] == "SELECT" or command[:4] == "SHOW":
        for r in cur.fetchall():
            print(r)

    # Ensure to commit changes
    # NOTE: Check if this should be more general, INSERT could be later on ???? !!!!
    if command[:6] == "INSERT":
        cnx.commit()

    print()

cur.close()
cnx.close()