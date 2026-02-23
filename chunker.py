import sys

# Chunk size
chunk_size = 500000

#File path
base_path = "C:\\Users\\Evan_\\Downloads\\Revature_Training\\Week_1\\Project_1\\Data"

# Chunks CSV file into separate files, while keeping header
def write_chunk(part, lines, header):
    file_name = f"{base_path}\\chunked_movies_{part}.csv"
    with open(file_name, "w", encoding="utf-8", errors="replace") as out:
        out.write(str(header))
    
        for row in lines:
            line_string = ",".join(row) + "\n"
            out.write(line_string)


def main():
        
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

        # If line count is divisible by chunk size, write to new file
        if count % chunk_size == 0:
            part_number = count // chunk_size
            write_chunk(part_number, lines, header)
            lines = []

    # Handle last chunk
    part_number = count // chunk_size
    if len(lines) > 0:   
        write_chunk((part_number) + 1, lines, header) 


if __name__ == "__main__":
    main() 