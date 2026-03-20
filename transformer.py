import pandas as pd
import re
import logging
from typing import Tuple
from lineage import LineageEvent

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

class Transformer:

    def __init__(self):
        logger.debug("Transformer initialized")

    def clean_cols(self, df: pd.DataFrame) -> pd.DataFrame:
        '''
        Returns all column names with lowercase letters and renames 'movie_name' to 'title'
        '''
        logger.info("Cleaning column names")
        original_cols = list(df.columns)
        
        df.columns = df.columns.str.lower()
        df = df.rename(columns={"movie_name": "title"})
        new_cols = list(df.columns)
        
        logger.debug(f"Columns after cleaning: {new_cols}")
        
        # Log lineage: column transformation
        LineageEvent(
            step="TRANSFORM-COLS",
            input_columns=original_cols,
            output_columns=new_cols,
            details=f"Lowercased columns, renamed 'movie_name' to 'title'"
        ).log_to_file()

        return df

    def add_year(self, df: pd.DataFrame) -> pd.DataFrame:
        '''
        Add a column for 'year' (from movie_title) to dataframe
        '''
        logger.info("Extracting year from movie titles")
        original_cols = list(df.columns)
        
        year = df["title"].str.extract(r'\s\((\d{4})\)')
        df["year"] = year
        extracted_years = df["year"].notna().sum()
        new_cols = list(df.columns)
        
        logger.info(f"Extracted year for {extracted_years} movies")
        
        # Log lineage: column added
        LineageEvent(
            step="TRANSFORM-YEAR",
            input_columns=original_cols,
            output_columns=new_cols,
            details=f"Added 'year' column, extracted from title"
        ).log_to_file()

        return df
    
    def clean_title(self, df: pd.DataFrame) -> pd.DataFrame:
        '''
        Remove year and translated titles from all movie titles
        '''
        logger.info("Cleaning movie titles (removing year and translations)")
        cols = list(df.columns)
        
        # Remove year from title
        df["title"] = df["title"].str.replace(r'\s\((\d{4})\)', '', regex=True)
        # Remove original title from title (foreign movies)
        df["title"] = df["title"].str.replace(r'\s\((.+)\)', '', regex=True)
        
        logger.info(f"Title cleaning complete")
        
        # Log lineage: data transformation (cleaning) - columns unchanged
        LineageEvent(
            step="TRANSFORM-TITLE",
            input_columns=cols,
            output_columns=cols,
            details="Cleaned titles: removed year (YYYY) and foreign title translations"
        ).log_to_file()

        return df
    
    def normalize(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        '''
        Split data into 4 tables:
        1. reviews: user_id, movie_index, rating
        2. movies: movie_index, title, year
        3. movie_genre (junction): movie_index, genre_index
        4. genres: genre_index, genre
        '''
        logger.info("Normalizing data")
        
        # Table 2: Movies - unique movies with index (create FIRST so we can reference it)
        logger.info("Creating movies dimension table")
        movie_df = df[["title", "year"]].copy().drop_duplicates().reset_index(drop=True)
        movie_df["movie_index"] = movie_df.index
        movie_df = movie_df[["movie_index", "title", "year"]]
        logger.info(f"Movies table created with {len(movie_df)} unique movies")
        
        # Create a mapping from (title, year) to movie_index for later use
        movie_mapping = movie_df.set_index(["title", "year"])["movie_index"].to_dict()
        
        # Table 1: Reviews - includes user_id, movie_index, rating
        logger.info("Creating reviews fact table")
        review_df = df[["user_id", "title", "year", "rating"]].copy()
        review_df = review_df.merge(
            movie_df[["movie_index", "title", "year"]],
            on=["title", "year"]
        )
        review_df = review_df[["user_id", "movie_index", "rating"]]
        logger.info(f"Reviews table created with {len(review_df)} reviews")
        
        # Table 4: Genres - unique genres with index
        logger.info("Creating genres dimension table")
        all_genres = df["genre"].str.split("|").explode().str.strip().unique()
        genre_df = pd.DataFrame({"genre": all_genres}).reset_index(drop=True)
        genre_df["genre_index"] = genre_df.index
        genre_df = genre_df[["genre_index", "genre"]]
        logger.info(f"Genres table created with {len(genre_df)} unique genres")
        
        # Create a mapping from genre name to genre_index
        genre_mapping = genre_df.set_index("genre")["genre_index"].to_dict()
        
        # Table 3: Junction table - links movies to genres
        logger.info("Creating movie-genre junction table")
        junction_rows = []
        for _, row in df.iterrows():
            title = row["title"]
            year = row["year"]
            genres = [g.strip() for g in row["genre"].split("|")]
            
            movie_index = movie_mapping.get((title, year))
            for genre in genres:
                genre_index = genre_mapping.get(genre)
                junction_rows.append({"movie_index": movie_index, "genre_index": genre_index})
        
        junction_df = pd.DataFrame(junction_rows).drop_duplicates().reset_index(drop=True)
        logger.info(f"Junction table created with {len(junction_df)} movie-genre relationships")
        
        # Log lineage event for normalization - track columns of each output table
        LineageEvent(
            step="TRANSFORM-NORM",
            input_columns=list(df.columns),
            output_columns=list(review_df.columns) + list(movie_df.columns) + list(genre_df.columns) + list(junction_df.columns),
            details=f"Normalized into 4 tables: reviews({len(review_df.columns)}), movies({len(movie_df.columns)}), genres({len(genre_df.columns)}), junction({len(junction_df.columns)})"
        ).log_to_file()
        
        logger.info("Normalization complete")
        return review_df, movie_df, junction_df, genre_df



#################
# Debugging Code #
#################

if __name__ == "__main__":
    logger.info("Starting transformer")
    
    BASE_PATH = "C:\\Users\\Evan_\\Downloads\\Revature_Training\\Week_1\\Project_1\\Data"
    CSV_PATH = "chunked_movies_50.csv"
    
    # Read data from CSV file to pandas dataframe
    file_path = f"{BASE_PATH}/{CSV_PATH}"
    logger.info(f"Loading data from: {file_path}")
    df = pd.read_csv(file_path)
    logger.info(f"Loaded {len(df)} rows")

    transformer = Transformer()

    df = transformer.clean_cols(df)
    df = transformer.add_year(df)
    df = transformer.clean_title(df)
    review_df, movie_df, junction_df, genre_df = transformer.normalize(df)

    logger.info("\n=== Reviews Table ===")
    logger.info(f"\n{review_df.head(20)}")
    logger.info(f"Reviews shape: {review_df.shape}")
    
    logger.info("\n=== Movies Table ===")
    logger.info(f"\n{movie_df.head(20)}")
    logger.info(f"Movies shape: {movie_df.shape}")
    
    logger.info("\n=== Movie-Genre Junction Table ===")
    logger.info(f"\n{junction_df.head(20)}")
    logger.info(f"Junction shape: {junction_df.shape}")
    
    logger.info("\n=== Genres Table ===")
    logger.info(f"\n{genre_df.head(20)}")
    logger.info(f"Genres shape: {genre_df.shape}")


