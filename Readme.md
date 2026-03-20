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
- lineage.py
- extractor.py
- transformer.py
- loader.py
- main.py

# movies_dataset.csv
This is a CSV file from Kaggle (https://www.kaggle.com/datasets/chaitanyahivlekar/large-movie-dataset/data) containing over 200,000 movies watched by 7,000+ unique users along with ratings and genre from IMDB. Contains columns for user_id, movie_name, rating, and genre. About 25 million rows (~1.6 GB).

# lineage.py
Data lineage module to track data transformations across the ETL pipeline

# extractor.py
Load movies_dataset.csv into pandas dataframe and enforce schema requirements.

# transformer.py
Clean and transform dataframe from extractor.py. Normalize user reviews, movie information, and genre information into separate dataframes.

# loader.py
Operates on dataframes from transformer.py and loads data into a data warehouse using SQLite.
Answers the following queries:
1. What are the top N highest user-rated movies by average rating?
2. Which users have contributed the most reviews?
3. What are the most popular genres (by average rating)?
4. Who are the harshest raters (users with lowest average ratings)?

# main.py
Main function call that orchestrates the data pipeline.
Calls extractor.py -> transformer.py -> loader.py.









