'''
Chunker script
'''
import sys
from pathlib import Path

# Chunk size
CHUNK_SIZE = 500000

#File path
BASE_PATH = "C:\\Users\\Evan_\\Downloads\\Revature_Training\\Week_1\\Project_1\\Data"
BASEPATH = Path(__file__).resolve().parent

def write_chunk(part, lines, header):
    '''
    Chunks CSV file into separate files, while keeping header
    '''
    file_name = f"{BASE_PATH}\\chunked_movies_{part}.csv"
    with open(file_name, "w", encoding="utf-8", errors="replace") as out:
        out.write(str(header))
        for row in lines:
            line_string = ",".join(row) + "\n"
            out.write(line_string)

def main():
    '''
    Main function
    '''

    RAWDATA = BASEPATH / "data" /"pokemon.csv"

    try:
        header = sys.stdin.readline()
    except IOError as error:
        print(f"{error}. Check file path.")
    count = 0
    lines = []
    # Read through CSV file line by line
    for line in sys.stdin:
        line = line.strip().split(',')
        count += 1
        lines.append(line)

        # If line count is perfectly divisible by chunk size, write to new file
        if count % CHUNK_SIZE == 0:
            part_number = count // CHUNK_SIZE
            write_chunk(part_number, lines, header)
            lines = []

    # Handle final chunk
    part_number = count // CHUNK_SIZE
    if len(lines) > 0:
        write_chunk((part_number) + 1, lines, header)

if __name__ == "__main__":
    main()
