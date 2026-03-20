'''
Loader module - Loads transformed data into SQLite data warehouse
and provides query functions
'''
import sqlite3
import pandas as pd
from typing import Tuple
import logging
from lineage import LineageEvent

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Database path
DB_PATH = "movies_warehouse.db"


class Loader:
    '''
    Handles loading dataframes into SQLite and running analytics queries
    '''

    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        logger.info(f"Connected to database: {db_path}")

    def create_tables(self):
        '''
        Create the database schema with proper foreign keys
        '''
        logger.info("Creating database schema (Snowflake schema)")
        self.conn.executescript('''
            PRAGMA foreign_keys = OFF;

            DROP TABLE IF EXISTS reviews;
            DROP TABLE IF EXISTS movie_genre_junction;
            DROP TABLE IF EXISTS genres;                    
            DROP TABLE IF EXISTS movies;

            PRAGMA foreign_keys = ON;

            CREATE TABLE movies (
                movie_index INTEGER PRIMARY KEY,
                title TEXT,
                year INTEGER
            );

            CREATE TABLE genres (
                genre_index INTEGER PRIMARY KEY,
                genre TEXT UNIQUE
            );

            CREATE TABLE movie_genre_junction (
                movie_index INTEGER,
                genre_index INTEGER,
                PRIMARY KEY (movie_index, genre_index),
                FOREIGN KEY (movie_index) REFERENCES movies(movie_index),
                FOREIGN KEY (genre_index) REFERENCES genres(genre_index)
            );
                                
            CREATE TABLE reviews (
                user_id INTEGER,
                movie_index INTEGER,
                rating FLOAT,
                FOREIGN KEY (movie_index) REFERENCES movies(movie_index)
            );

        ''')
        self.conn.commit()
        logger.info("Tables created successfully: movies, genres, movie_genre_junction, reviews")

    def load_data(self, review_df: pd.DataFrame, movie_df: pd.DataFrame,
                  junction_df: pd.DataFrame, genre_df: pd.DataFrame) -> None:
        '''
        Load all dataframes into the database
        '''
        logger.info("Loading data into warehouse tables...")
        
        logger.debug(f"Loading {len(movie_df)} movies...")
        movie_df.to_sql('movies', self.conn, if_exists='append', index=False)
        
        logger.debug(f"Loading {len(genre_df)} genres...")
        genre_df.to_sql('genres', self.conn, if_exists='append', index=False)
        
        logger.debug(f"Loading {len(junction_df)} movie-genre relationships...")
        junction_df.to_sql('movie_genre_junction', self.conn, if_exists='append', index=False)
        
        logger.debug(f"Loading {len(review_df)} reviews...")
        review_df.to_sql('reviews', self.conn, if_exists='append', index=False)
        
        self.conn.commit()
        logger.info("Data loaded successfully")
        
        # Log lineage event - track all columns loaded
        all_cols = list(review_df.columns) + list(movie_df.columns) + list(genre_df.columns) + list(junction_df.columns)
        LineageEvent(
            step="LOAD",
            input_columns=all_cols,
            output_columns=all_cols,
            details=f"Loaded 4 tables into SQLite: {self.db_path}"
        ).log_to_file()

    def get_top_rated_movies(self,  min_reviews: int = 10, limit: int = 10) -> pd.DataFrame:
        '''
        Query: Get top N highest user-rated movies by average rating
        Only include movies with at least min_reviews reviews for statistical significance
        '''
        logger.debug(f"Querying top {limit} rated movies (min {min_reviews} reviews)")
        query = '''
            SELECT 
                m.movie_index,
                m.title,
                m.year,
                ROUND(AVG(r.rating), 2) as avg_rating,
                COUNT(r.rating) as review_count
            FROM movies AS m
            JOIN reviews AS r ON r.movie_index = m.movie_index
            GROUP BY m.movie_index, m.title, m.year
            HAVING review_count >= ?
            ORDER BY avg_rating DESC, review_count DESC
            LIMIT ?
        '''
        result = pd.read_sql_query(query, self.conn, params=(min_reviews, limit))
        logger.info(f"Retrieved {len(result)} top rated movies")
        return result

    def get_most_active_users(self, limit: int = 10) -> pd.DataFrame:
        '''
        Query: Get the most active users (users who contributed the most reviews)
        '''
        logger.debug(f"Querying top {limit} most active users")
        query = '''
            SELECT 
                user_id,
                COUNT(*) as review_count
            FROM reviews
            GROUP BY user_id
            ORDER BY review_count DESC
            LIMIT ?
        '''
        result = pd.read_sql_query(query, self.conn, params=(limit,))
        logger.info(f"Retrieved {len(result)} most active users")
        return result
    
    def get_most_popular_genres(self) -> pd.DataFrame:
        '''
        Query: Get the most 10 popular genres based on average movie ratings
        '''
        logger.debug("Querying most popular genres")
        query = '''
            SELECT
                g.genre,
                ROUND(AVG(r.rating), 2) as avg_rating,
                COUNT(r.rating) as review_count
            FROM genres AS g
            JOIN movie_genre_junction AS j ON j.genre_index = g.genre_index
            JOIN movies AS m ON m.movie_index = j.movie_index
            JOIN reviews AS r ON r.movie_index = m.movie_index
            GROUP BY g.genre
            ORDER BY avg_rating DESC, review_count DESC
            LIMIT 10
        '''
        result = pd.read_sql_query(query, self.conn)
        logger.info(f"Retrieved {len(result)} genres")
        return result
    
    def harshest_raters(self, min_reviews: int = 10, limit: int = 10) -> pd.DataFrame:
        '''
        Query: Get the harshest raters (users with lowest average ratings)
        '''
        logger.debug(f"Querying top {limit} harshest raters (min {min_reviews} reviews)")
        query = '''
            SELECT 
                user_id,
                ROUND(AVG(rating), 2) as avg_rating,
                COUNT(*) as review_count
            FROM reviews
            GROUP BY user_id
            HAVING review_count >= ?
            ORDER BY avg_rating ASC, review_count DESC
            LIMIT ?
        '''
        result = pd.read_sql_query(query, self.conn, params=(min_reviews, limit))
        logger.info(f"Retrieved {len(result)} top rated movies")
        return result

    def close(self):
        '''
        Close database connection
        '''
        self.conn.close()
        logger.info("Database connection closed")


#################
# Debugging Code #
#################

if __name__ == "__main__":
    logger.info("Starting loader")
    
    # Example usage for testing
    from transformer import Transformer

    BASE_PATH = "C:\\Users\\Evan_\\Downloads\\Revature_Training\\Week_1\\Project_1\\Data"
    CSV_PATH = "chunked_movies_50.csv"

    # Transform data
    logger.info("Loading and transforming data...")
    df = pd.read_csv(f"{BASE_PATH}/{CSV_PATH}")
    transformer = Transformer()
    df = transformer.clean_cols(df)
    df = transformer.add_year(df)
    df = transformer.clean_title(df)
    review_df, movie_df, junction_df, genre_df = transformer.normalize(df)

    # Load into database
    loader = Loader()
    loader.create_tables()
    loader.load_data(review_df, movie_df, junction_df, genre_df)

    # Run queries
    logger.info("\n=== Top 10 Highest Rated Movies ===")
    top_movies = loader.get_top_rated_movies(1, 10)
    logger.info(f"\n{top_movies}")

    logger.info("\n=== Top 10 Most Active Users ===")
    top_users = loader.get_most_active_users(10)
    logger.info(f"\n{top_users}")

    logger.info("\n=== Most Popular Genres ===")
    popular_genres = loader.get_most_popular_genres()
    logger.info(f"\n{popular_genres}")

    logger.info("\n=== Harshest Raters ===")
    hardest_raters = loader.harshest_raters(10, 10)
    logger.info(f"\n{hardest_raters}")

    loader.close()
