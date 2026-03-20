''''
This module reads movies_dataset.csv into a pandas dataframe
'''
import pandas as pd
import logging
from lineage import LineageEvent, LINEAGE_FILE

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

BASE_PATH = "C:\\Users\\Evan_\\Downloads\\Revature_Training\\Week_1\\Project_1\\Data"
CSV_PATH = "chunked_movies_50.csv"

class Schema:
    # User unchangeable attributes
    EXPECTED_COLS = ["User_Id", "Movie_Name", "Rating", "Genre"]

    def __init__(self) -> None:
        logger.debug("Schema validator initialized")

    def enforce_schema(self, df: pd.DataFrame) -> pd.DataFrame:
        '''
        Check for missing columns in the raw data and enforce types
        '''
        logger.info(f"Enforcing schema on dataframe with shape: {df.shape}")
        logger.debug(f"Original columns: {list(df.columns)}")
        
        # Lowercase column names
        df.columns = df.columns.str.lower()
        expected_cols_lower = [col.lower() for col in self.EXPECTED_COLS]
        logger.debug(f"Lowercased columns: {list(df.columns)}")
        
        # Check for missing columns
        missing_cols = [col for col in expected_cols_lower if col not in df.columns]
        if missing_cols:
            logger.error(f"Missing columns in raw data: {missing_cols}")
            raise ValueError(f"Schema Mismatch: Missing {missing_cols} column(s)")
        logger.info(f"All expected columns found: {expected_cols_lower}")
        
        # Cast user_id to integer, movie_name and genre to string, and rating to float
        logger.debug("Casting column types...")
        df["user_id"] = pd.to_numeric(df["user_id"], errors="coerce")
        df["movie_name"] = df["movie_name"].astype(str).str.strip()
        df["genre"] = df["genre"].astype(str).str.strip()
        df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
        logger.info("Schema enforcement complete - all columns cast to correct types")
        
        return df
    
    def drop_na(self, df: pd.DataFrame) -> pd.DataFrame:
        '''
        Drop rows with missing values
        '''
        input_cols = list(df.columns)
        initial_rows = len(df)
        expected_cols_lower = [col.lower() for col in self.EXPECTED_COLS]
        df = df.dropna(subset=expected_cols_lower).copy()
        dropped_rows = initial_rows - len(df)
        output_cols = list(df.columns)
        
        logger.info(f"Dropped {dropped_rows} rows with missing values")
        logger.info(f"Final dataframe shape: {df.shape}")
        
        # Log lineage event - columns unchanged, just dropped rows
        LineageEvent(
            step="EXTRACT",
            input_columns=input_cols,
            output_columns=output_cols,
            details=f"Dropped {dropped_rows} rows with null values"
        ).log_to_file()

        return df
    

#################
# Debugging Code #
#################

if __name__ == "__main__":
    logger.info("Starting extractor")
    try:
        # Read data from CSV file to pandas dataframe
        file_path = f"{BASE_PATH}/{CSV_PATH}"
        logger.info(f"Reading CSV from: {file_path}")
        df = pd.read_csv(file_path)
        logger.info(f"CSV loaded successfully with {len(df)} rows")
        
        schema = Schema()
        df = schema.enforce_schema(df)
        df = schema.drop_na(df)
        logger.info(f"Raw data successfully validated - {len(df)} rows meet schema requirements")

    except FileNotFoundError as error:
        logger.error(f"File not found: {error}. Check file path.")
    except Exception as error:
        logger.error(f"Unexpected error: {error}")