import sys

def main():

    try:
        # Check for correct number of arguments
        if len(sys.argv) < 4:
            raise IndexError("Not enough arguments. Please enter a sort method, minimum number of reviews, and amount of results.")
        
        # Get sort method, minimum number of user reviews, and amount of results to display
        sort_method = sys.argv[1].lower() 
        min_rating = int(sys.argv[2])
        items = int(sys.argv[3])

        # Check if sort method is valid
        if sort_method not in ["ascending", "descending"]:
            raise ValueError("Invalid sort method. Please enter 'ascending' or 'descending'.")
        
        # Check if minimum number of user reviews and amount of results to display are greater than 0
        if min_rating < 0 or items < 0:
            raise ValueError("Minimum number of reviews and/or amount of results must be greater than 0.")

    
    except (IndexError, ValueError) as error:
        print(error)
        print("Usage: python highest_rating.py <sort_method> <minimum_number_of_reviews> <amount_of_results>")
        sys.exit(1)


    master_movie_ratings = {}

    # Parse through movie reviews
    for line in sys.stdin:
        line = line.strip()
        if not line or not line.startswith("MOVIE|"):
            continue

        parts = line.split('|')

        # Add movie title and ratings to master dictionary
        try:
            title = parts[1]
            ratings = [float(r) for r in parts[3:]]
            
            if title not in master_movie_ratings:
                master_movie_ratings[title] = []

            master_movie_ratings[title].extend(ratings)
        
        except (ValueError, IndexError):
            continue

    # Calculate average rating and number of user reviews for each movie
    # Only calculated if minimum number of user reviews is met
    results = []
    for title, ratings in master_movie_ratings.items():
        
        if len(ratings) >= min_rating:
            avg = sum(ratings) / len(ratings)
            results.append((title, avg, len(ratings)))


    # Sort results by increasing or decreasing average rating
    if sort_method == "descending":
        results.sort(key = lambda x: x[1], reverse = True)
    elif sort_method == "ascending":
        results.sort(key = lambda x: x[1], reverse = False)

    # Print results
    print(f"{'MOVIE TITLE':<75} | {'AVG RATING'} | {'REVIEWS'}")
    print("-" * 75)

    for title, avg, count in results[:items]:
        print(f"{title:<75} | {avg:.2f} | {count}")

if __name__ == "__main__": 
    main()