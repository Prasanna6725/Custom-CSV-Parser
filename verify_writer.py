import csv

from Custom_csv_writer import CustomCsvWriter

rows = [
    ["a", "b,c", 'he said "hi"', "ok"],
    ["line\nbreak", "simple", ""],
    ['quote"inside', "text", "tail,"],
]

# Write using custom writer
with open("writer_output.csv", "w", encoding="utf-8") as f:
    writer = CustomCsvWriter(f)
    writer.writerows(rows)

# Read back using Python's csv module to confirm correctness
read_back = []
with open("writer_output.csv", "r", encoding="utf-8") as f:
    for r in csv.reader(f):
        read_back.append(r)

print("Original rows:", rows)
print("Read-back rows:", read_back)

assert read_back == [
    [str(x) for x in row] for row in rows
], "Writer verification FAILED"

print("Writer verification PASSED ✔")
