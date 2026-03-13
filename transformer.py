import pandas as pd
import re
import logging

logging.basicConfig(level=logging.INFO)

class Transformer:

    def __init__(self):
        pass

    def clean_cols(self, df: pd.DataFrame) -> pd.DataFrame:
        '''
        Returns all column names with lowercase letters and renames 'movie_name' to 'title'
        '''

        df.columns = df.columns.str.lower()
        df = df.rename(columns={"movie_name": "title"})

        return df

    def add_year(self, df: pd.DataFrame) -> pd.DataFrame:
        '''
        Add a column for 'year' (from movie_title) to dataframe
        '''

        year = df["title"].str.extract(r'\s\((\d{4})\)')
        df["year"] = year

        return df
    
    def clean_title(self, df: pd.DataFrame) -> pd.DataFrame:
        '''
        Remove year and translated titles from all movie titles
        '''

        # Remove year from title
        df["title"] = df["title"].str.replace(r'\s\((\d{4})\)', '', regex=True)
        # Remove original title from title (foreign movies)
        df["title"] = df["title"].str.replace(r'\s\((.+)\)', '', regex=True)

        return df
    
    def normalize(self, df: pd.DataFrame) -> pd.DataFrame:
        '''
        Split user reviews and movie information into separate dataframes
        '''

        review_df = df[["user_id", "title", "rating"]].copy()
        movie_df = df[["title", "year", "genre"]].copy().drop_duplicates()

        return review_df, movie_df



#################
# Debugging Code #
#################

BASE_PATH = "C:\\Users\\Evan_\\Downloads\\Revature_Training\\Week_1\\Project_1\\Data"
CSV_PATH = "chunked_movies_51.csv"
# Read data from CSV file to pandas dataframe
df = pd.read_csv(f"{BASE_PATH}/{CSV_PATH}")

transformer = Transformer()

df = transformer.clean_cols(df)
df = transformer.add_year(df)
df = transformer.clean_title(df)
review_df, movie_df = transformer.normalize(df)

movie_df["genre"] = movie_df["genre"].str.split("|")
genres = movie_df["genre"].explode()

print(review_df.head(20))
print(genres)


