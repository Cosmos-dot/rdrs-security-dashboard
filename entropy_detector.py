
import math
from collections import Counter

# Files at or above this entropy are flagged as suspicious
ENTROPY_THRESHOLD = 7.0


def calculate_entropy(data):
    if not data:
        return 0.0
    counts = Counter(data)
    entropy = 0.0

    for count in counts.values():
        probability = count / len(data)
        entropy -= probability * math.log2(probability)

    return entropy


def calculate_file_entropy(file_path):
    with open(file_path, "rb") as file:
        data = file.read(65536)

    return calculate_entropy(data)


if __name__ == "__main__":
    file_path = "data/final_test.txt"

    result = calculate_file_entropy(file_path)

    print("RDRS - File Entropy Detector")
    print("File:", file_path)
    print("Entropy:", round(result, 2))