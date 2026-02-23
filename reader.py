import csv
import sys

# Movie dictionary: {"Movie Title": [rating1, rating2]}
movie_scores = {}


def main():

    # Open CSV file and append movie titles and ratings to movie_scores dictionary
    reader = csv.reader(sys.stdin)
    
    for row in reader: 
        try: 
            # Get movie title and user rating from columns 1 and 2
            title = row[2]
            rating = row[3]

            # Add movie title and rating to movie_scores dictionary
            if title not in movie_scores:
                movie_scores[title] = []

            movie_scores[title].append(rating)


        except (ValueError, IndexError):
            continue

    # Print movie title, number of ratings, and ratings for each movie
    for movie, ratings in movie_scores.items():
        ratings_str = '|'.join(str(r) for r in ratings)
        print(f"MOVIE|{movie}|{len(ratings)}|{ratings_str}")

if __name__ == "__main__":
    main()
