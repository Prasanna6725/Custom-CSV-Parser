# verify_reader.py
from Custom_csv_reader import CustomCsvReader

sample = 'a,b,c\n"hello, world",2,3\n4,"he said ""hi""",6\n"multi\nline",x,y\n'
open("tmp_verify.csv", "w", encoding="utf-8").write(sample)

with open("tmp_verify.csv", "r", encoding="utf-8") as f:
    for row in CustomCsvReader(f):
        print(repr(row))
