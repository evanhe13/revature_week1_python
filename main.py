'''
Main orchestration script for the ETL pipeline
'''
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime

# Import pipeline modules
from extractor import Schema
from transformer import Transformer
from loader import Loader
from lineage import init_lineage_log, log_lineage, LINEAGE_FILE

# Configuration
BASE_PATH = "C:\\Users\\Evan_\\Downloads\\Revature_Training\\Week_1\\Project_1\\Data"
CSV_PATH = "movies_dataset.csv"
DB_PATH = "movies_warehouse.db"


# Simple logging function using print
def log(level: str, message: str):
    '''
    Print log message with timestamp and level
    '''
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"{timestamp} - main.py - {level} - {message}")


def extract(file_path: str) -> pd.DataFrame:
    '''
    Extract phase: Load raw CSV and validate schema
    '''
    log("INFO", "=" * 50)
    log("INFO", "PHASE 1: EXTRACTION")
    log("INFO", "=" * 50)
    start_time = datetime.now()
    
    log("INFO", f"Starting extraction from: {file_path}")
    
    # Read CSV
    log("DEBUG", "Reading CSV file...")
    df = pd.read_csv(file_path)
    log("INFO", f"Loaded {len(df)} rows from CSV")
    
    # Validate and enforce schema
    log("INFO", "Validating schema...")
    schema = Schema()
    df = schema.enforce_schema(df)
    df = schema.drop_na(df)
    
    elapsed = (datetime.now() - start_time).total_seconds()
    log("INFO", f"Extraction complete. {len(df)} rows after validation (took {elapsed:.2f}s)")
    return df


def transform(df: pd.DataFrame) -> tuple:
    '''
    Transform phase: Clean and normalize data into 4 tables
    '''
    log("INFO", "=" * 50)
    log("INFO", "PHASE 2: TRANSFORMATION")
    log("INFO", "=" * 50)
    start_time = datetime.now()
    
    transformer = Transformer()
    
    # Clean columns
    log("DEBUG", "Cleaning column names...")
    df = transformer.clean_cols(df)
    log("INFO", "Cleaned column names")
    
    # Extract year from title
    log("DEBUG", "Extracting year from titles...")
    df = transformer.add_year(df)
    log("INFO", "Extracted year from titles")
    
    # Clean titles (remove year, translations)
    log("DEBUG", "Cleaning movie titles...")
    df = transformer.clean_title(df)
    log("INFO", "Cleaned titles")
    
    # Normalize into 4 tables
    log("INFO", "Normalizing into Snowflake schema (4 tables)...")
    review_df, movie_df, junction_df, genre_df = transformer.normalize(df)
    log("INFO", f"Normalization complete: {len(review_df)} reviews, {len(movie_df)} movies, {len(genre_df)} genres, {len(junction_df)} movie-genre links")
    
    elapsed = (datetime.now() - start_time).total_seconds()
    log("INFO", f"Transformation complete (took {elapsed:.2f}s)")
    return review_df, movie_df, junction_df, genre_df


def load(review_df, movie_df, junction_df, genre_df, db_path: str) -> Loader:
    '''
    Load phase: Create tables and load data into SQLite
    '''
    log("INFO", "=" * 50)
    log("INFO", "PHASE 3: LOAD")
    log("INFO", "=" * 50)
    start_time = datetime.now()
    
    log("INFO", f"Starting load into: {db_path}")
    
    loader = Loader(db_path)
    loader.create_tables()
    loader.load_data(review_df, movie_df, junction_df, genre_df)
    
    elapsed = (datetime.now() - start_time).total_seconds()
    log("INFO", f"Load complete (took {elapsed:.2f}s)")
    return loader


def visualize_top_movies(df, filename="top_movies.png"):
    '''Visualize top rated movies'''
    fig, ax = plt.subplots(figsize=(12, 6))
    
    # Truncate long titles for display
    titles = [t[:30] + "..." if len(t) > 30 else t for t in df['title']]
    
    bars = ax.barh(titles, df['avg_rating'], color='steelblue')
    ax.set_xlabel('Average Rating', fontsize=12)
    ax.set_ylabel('Movie', fontsize=12)
    ax.set_title('Top 10 Highest Rated Movies', fontsize=14, fontweight='bold')
    ax.set_xlim(0, 5.5)
    
    # Add rating labels on bars
    for bar, rating in zip(bars, df['avg_rating']):
        ax.text(bar.get_width() + 0.05, bar.get_y() + bar.get_height()/2, 
                f'{rating:.2f}', va='center', fontsize=10)
    
    plt.tight_layout()
    plt.savefig(filename, dpi=150, bbox_inches='tight')
    log("INFO", f"Saved visualization: {filename}")
    plt.close()


def visualize_active_users(df, filename="active_users.png"):
    '''Visualize most active users'''
    fig, ax = plt.subplots(figsize=(10, 6))
    
    ax.bar(range(len(df)), df['review_count'], color='green', alpha=0.7)
    ax.set_xlabel('User Rank', fontsize=12)
    ax.set_ylabel('Number of Reviews', fontsize=12)
    ax.set_title('Top 10 Most Active Users', fontsize=14, fontweight='bold')
    ax.set_xticks(range(len(df)))
    ax.set_xticklabels([f"User {uid}" for uid in df['user_id']], rotation=45, ha='right')
    
    plt.tight_layout()
    plt.savefig(filename, dpi=150, bbox_inches='tight')
    log("INFO", f"Saved visualization: {filename}")
    plt.close()


def visualize_popular_genres(df, filename="popular_genres.png"):
    '''Visualize most popular genres by average rating'''
    fig, ax = plt.subplots(figsize=(10, 6))
    
    colors = plt.cm.viridis([i/len(df) for i in range(len(df))])
    bars = ax.bar(df['genre'], df['avg_rating'], color=colors)
    ax.set_xlabel('Genre', fontsize=12)
    ax.set_ylabel('Average Rating', fontsize=12)
    ax.set_title('Most Popular Genres by Average Rating', fontsize=14, fontweight='bold')
    ax.set_ylim(0, 5)
    ax.tick_params(axis='x', rotation=45)
    
    # Add rating labels on bars
    for bar, rating in zip(bars, df['avg_rating']):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.05, 
                f'{rating:.2f}', ha='center', fontsize=9)
    
    plt.tight_layout()
    plt.savefig(filename, dpi=150, bbox_inches='tight')
    log("INFO", f"Saved visualization: {filename}")
    plt.close()


def visualize_harshest_raters(df, filename="harshest_raters.png"):
    '''Visualize harshest raters (lowest average ratings)'''
    fig, ax = plt.subplots(figsize=(10, 6))
    
    ax.barh(range(len(df)), df['avg_rating'], color='crimson', alpha=0.7)
    ax.set_xlabel('Average Rating Given', fontsize=12)
    ax.set_ylabel('User', fontsize=12)
    ax.set_title('Top 10 Harshest Raters (Lowest Average Ratings)', fontsize=14, fontweight='bold')
    ax.set_yticks(range(len(df)))
    ax.set_yticklabels([f"User {uid}" for uid in df['user_id']])
    ax.set_xlim(0, 5)
    
    # Add rating labels
    for i, rating in enumerate(df['avg_rating']):
        ax.text(rating + 0.05, i, f'{rating:.2f}', va='center', fontsize=10)
    
    plt.tight_layout()
    plt.savefig(filename, dpi=150, bbox_inches='tight')
    log("INFO", f"Saved visualization: {filename}")
    plt.close()


def run_analytics(loader: Loader):
    '''
    Run sample analytics queries and generate visualizations
    '''
    log("INFO", "=" * 50)
    log("INFO", "PHASE 4: ANALYTICS & VISUALIZATION")
    log("INFO", "=" * 50)
    start_time = datetime.now()
    
    print("\n" + "="*50)
    print("ANALYTICS RESULTS")
    print("="*50)
    
    # Query 1: Top rated movies
    log("INFO", "Querying top rated movies...")
    print("\n=== Top 10 Highest Rated Movies (min 10 reviews) ===")
    top_movies = loader.get_top_rated_movies(min_reviews=1000, limit=10)
    print(top_movies)
    visualize_top_movies(top_movies, "top_movies.png")
    
    # Query 2: Most active users
    log("INFO", "Querying most active users...")
    print("\n=== Top 10 Most Active Users ===")
    top_users = loader.get_most_active_users(limit=10)
    print(top_users)
    visualize_active_users(top_users, "active_users.png")
    
    # Query 3: Most popular genres
    log("INFO", "Querying most popular genres...")
    print("\n=== Most Popular Genres (by average rating) ===")
    popular_genres = loader.get_most_popular_genres()
    print(popular_genres)
    visualize_popular_genres(popular_genres, "popular_genres.png")
    
    # Query 4: Harshest raters
    log("INFO", "Querying harshest raters...")
    print("\n=== Top 10 Harshest Raters (min 10 reviews) ===")
    harshest = loader.harshest_raters(min_reviews=100, limit=10)
    print(harshest)
    visualize_harshest_raters(harshest, "harshest_raters.png")
    
    elapsed = (datetime.now() - start_time).total_seconds()
    log("INFO", f"Analytics & visualizations complete (took {elapsed:.2f}s)")
    log("INFO", "Saved figures: top_movies.png, active_users.png, popular_genres.png, harshest_raters.png")


def main():
    '''
    Main ETL pipeline orchestration with data lineage tracking
    '''
    pipeline_start = datetime.now()
    
    # Initialize lineage log file (header only)
    init_lineage_log()
    
    log("INFO", "=" * 60)
    log("INFO", "ETL PIPELINE START")
    log("INFO", "=" * 60)
    log("INFO", f"Configuration: BASE_PATH={BASE_PATH}, CSV={CSV_PATH}, DB={DB_PATH}")
    
    try:
        # Phase 1: Extract (lineage logged in extractor.py)
        file_path = f"{BASE_PATH}/{CSV_PATH}"
        raw_df = extract(file_path)
        
        # Phase 2: Transform (lineage logged in transformer.py)
        review_df, movie_df, junction_df, genre_df = transform(raw_df)
        
        # Phase 3: Load (lineage logged in loader.py)
        loader = load(review_df, movie_df, junction_df, genre_df, DB_PATH)
        
        # Phase 4: Analytics
        run_analytics(loader)
        
        # Cleanup
        loader.close()
        
        total_elapsed = (datetime.now() - pipeline_start).total_seconds()
        
        # Final lineage entry
        log_lineage(
            step="COMPLETE",
            input_columns=list(review_df.columns),
            output_columns=list(review_df.columns),
            details=f"Pipeline finished in {total_elapsed:.2f}s"
        )
        
        log("INFO", "=" * 60)
        log("INFO", "ETL PIPELINE COMPLETE")
        log("INFO", f"Total execution time: {total_elapsed:.2f}s")
        log("INFO", f"Lineage log saved to: {LINEAGE_FILE}")
        log("INFO", "=" * 60)
        
    except FileNotFoundError as e:
        log("ERROR", f"File not found: {e}")
        raise
    except ValueError as e:
        log("ERROR", f"Schema validation failed: {e}")
        raise
    except Exception as e:
        log("ERROR", f"Pipeline failed: {e}")
        raise


if __name__ == "__main__":
    main()
