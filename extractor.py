''''
This module reads movies_dataset.csv into a pandas datafrme
'''
import pandas as pd
import logging

# ******** SAVE TO ITS OWN MODULE: config.py
BASE_PATH = "C:\\Users\\Evan_\\Downloads\\Revature_Training\\Week_1\\Project_1\\Data"
CSV_PATH = "chunked_movies_51.csv"


logging.basicConfig(level=logging.DEBUG)

###################################
# OOP approach to open CSV #
###################################

# ******** SAVE TO ITS OWN MODULE: schema.py
class Schema:
    # User unchangeable attrributes
    EXPECTED_COLS = ["User_Id", "Movie_Name", "Rating", "Genre"]

    def __init__(self) -> None:
        pass

    def enforce_schema(self, df: pd.DataFrame) -> pd.DataFrame:
        '''
        Check for missing columns in the raw data
        '''

        # Check for missing columns
        missing_cols = [col for col in self.EXPECTED_COLS if col not in df.columns]
        if missing_cols:
            logging.error(f"Missing columns in raw data: {missing_cols}")
            raise ValueError(f"Schema Mismatch: Missing {missing_cols} column(s)")
        
        # Cast user_id to integer, movie_name and genre to string, and rating to float
        df["user_id"] = pd.to_numeric(df["user_id"], errors="coerce")
        df["movie_name"] = df["movie_name"].astype(str).str.strip()
        df["genre"] = df["genre"].astype(str).str.strip()
        df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
        
        return df
    
    def drop_na(self, df: pd.DataFrame) -> pd.DataFrame:
        '''
        Drop rows with missing values
        '''

        # Drop rows with any NaNs
        df = df.dropna(subset=self.EXPECTED_COLS).copy()

        return df
    

if __name__ == "__main__":
    try:
        # Read data from CSV file to pandas dataframe
        df = pd.read_csv(f"{BASE_PATH}/{CSV_PATH}")
        schema = Schema()
        df = schema.enforce_schema(df)
        df = schema.drop_na(df)
        logging.info(f"Raw data successfully read and meets schema requirements")

    except FileNotFoundError as error:
        logging.error(f"{error}. Check file path.")







###################################
# Basic approach to open CSV #
###################################

# try:
#     # Read data from CSV file to pandas dataframe
#     df = pd.read_csv(f"{BASE_PATH}/{CSV_PATH}")

#     # Check for missing columns
#     EXPECTED_COLS = ["User_Id", "Movie_Name", "Rating", "Genre"]
#     missing_cols = []
#     for col in EXPECTED_COLS:
#         if col not in df.columns:
#             missing_cols.append(col)

#     if len(missing_cols) > 0:
#         logging.error(f"Missing columns in raw data: {missing_cols}")
#         raise ValueError(f"Schema Mismatch: Missing {missing_cols} column(s)")

# except FileNotFoundError as error:
#     logging.error(f"{error}. Check file path.")

