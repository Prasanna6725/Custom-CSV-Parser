import csv
import random


def generate_dataset(path="synthetic_data.csv", rows=10000, cols=5):
    random.seed(42)
    data = []

    for i in range(rows):
        row = []
        for j in range(cols):
            r = random.random()
            if r < 0.7:
                field = f"value_{i}_{j}"
            elif r < 0.85:
                field = f"value,with,comma_{i}_{j}"
            elif r < 0.95:
                field = f'he said "{i}_{j}"'
            else:
                field = f"multi\nline_{i}_{j}"
            row.append(field)
        data.append(row)

    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerows(data)

    print(f"Dataset generated: {path}")


if __name__ == "__main__":
    generate_dataset()
