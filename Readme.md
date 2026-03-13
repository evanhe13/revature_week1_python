# Project Requirements
A data pipeline built with Python using pandas and SQL, using ETL to load a dataset, clean/transform it, and store output into a data warehouse.

# Software Requirements
- Python 3+
- Pandas
- SQL (SQLite/Postges/Other)
- Data Warehouse
- Large dataset
- Logging (Software/Data Lineage)
- Classes and Modules (Proper SCHEMA and agile development practices)
- Hosted on GitHub


## Optional
- Numpy
- Matplotlib (or other visualization library)
- AWS (RDS or EC2)
- Advanced data formats (Parquet)
- Daemon process (ideally with cron job)


# Project Structure
- movies_dataset.csv
- chunker.py
- schema.py
- config.py
- extractor.py
- transformer.py
- loader.py
- main.py

# movies_dataset.csv
This is a CSV file from Kaggle (https://www.kaggle.com/datasets/chaitanyahivlekar/large-movie-dataset/data) containing over 200,000 movies watched by 7,000+ unique users along with ratings and genre from IMDB. Contains columns for user_id, movie_name, rating, and genre. About 25 million rows (~1.6 GB).

# chunker.py
Script to split CSV file into multiple smaller CSV files containing 500,000 rows each.

# schema.py
Module with class and methods to enforce schema requirements of data.

# config.py
Module with constants for file paths.

# extractor.py
Load movies_dataset.csv into pandas dataframe and enforce schema requirements.

# transformer.py
Clean and transform dataframe from extractor.py. Normalize user reviews and movie information into separate dataframes.

# loader.py
Operates on dataframes from transformer.py and loads data into a data warehouse using SQLite.

# main.py
Main function call that orchestrates the data pipeline.
Calls chunker.py -> extractor.py -> transformer.py -> loader.py.









