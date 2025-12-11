# run_benchmark.py  -- fair benchmark, no pandas inside timed loops
import csv
import json
import statistics
import timeit

from Custom_csv_reader import CustomCsvReader
from Custom_csv_writer import CustomCsvWriter

DATA_FILE = "synthetic_data.csv"
OUT_CUSTOM = "writer_custom_output.csv"
OUT_STD = "writer_std_output.csv"
REPEATS = 3

# --- prepare data for writer benchmarks (load once, outside timed section) ---
rows_for_writing = []
with open(DATA_FILE, "r", encoding="utf-8", newline="") as f:
    # use standard csv to get canonical rows
    for r in csv.reader(f):
        rows_for_writing.append(r)


# For reader benchmarks we will read directly from disk (streaming).
def read_custom():
    cnt = 0
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        for _ in CustomCsvReader(f):
            cnt += 1
    return cnt


def read_std():
    cnt = 0
    with open(DATA_FILE, "r", encoding="utf-8", newline="") as f:
        for _ in csv.reader(f):
            cnt += 1
    return cnt


def write_custom():
    with open(OUT_CUSTOM, "w", encoding="utf-8", newline="") as f:
        w = CustomCsvWriter(f)
        w.writerows(rows_for_writing)


def write_std():
    with open(OUT_STD, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerows(rows_for_writing)


def bench_func(fn, repeats=REPEATS):
    times = []
    for _ in range(repeats):
        t = timeit.timeit(fn, number=1, globals=globals())
        times.append(t)
    return {"times": times, "avg": statistics.mean(times)}


if __name__ == "__main__":
    print("Benchmarking...")

    r_custom = bench_func(lambda: read_custom())
    r_std = bench_func(lambda: read_std())

    w_custom = bench_func(lambda: write_custom())
    w_std = bench_func(lambda: write_std())

    results = {
        "read_custom": r_custom,
        "read_std": r_std,
        "write_custom": w_custom,
        "write_std": w_std,
    }

    print(
        json.dumps(
            {
                "read_custom_avg": r_custom["avg"],
                "read_std_avg": r_std["avg"],
                "write_custom_avg": w_custom["avg"],
                "write_std_avg": w_std["avg"],
            },
            indent=2,
        )
    )

    # Save results
    with open("benchmark_results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    print("Done. Results saved to benchmark_results.json")
