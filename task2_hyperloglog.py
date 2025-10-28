import hashlib
import time
import json
from math import log, pow


class HyperLogLog:
    """
    Probabilistic cardinality estimation algorithm.

    HyperLogLog estimates the number of distinct elements in a dataset
    using a small, fixed amount of memory with good accuracy.
    """

    def __init__(self, precision=14):
        """
        Initialize HyperLogLog with specified precision.

        Args:
            precision: Number of bits for register addressing (default 14)
                      Higher precision = more accuracy but more memory
        """
        self.precision = precision
        self.m = 1 << precision
        self.registers = [0] * self.m
        self.alpha = self._get_alpha()

    def _get_alpha(self):
        """
        Calculate the bias correction constant alpha based on register count.

        Returns:
            Alpha constant for cardinality estimation formula
        """
        if self.m >= 128:
            return 0.7213 / (1 + 1.079 / self.m)
        elif self.m >= 64:
            return 0.709
        elif self.m >= 32:
            return 0.697
        elif self.m >= 16:
            return 0.673
        else:
            return 0.5

    def _hash(self, item):
        """
        Generate hash value for an item.

        Args:
            item: Item to hash

        Returns:
            Integer hash value
        """
        return int(hashlib.md5(item.encode()).hexdigest(), 16)

    def add(self, item):
        """
        Add an item to the HyperLogLog structure.

        Args:
            item: Item to add (will be hashed)
        """
        hash_value = self._hash(item)

        index = hash_value & (self.m - 1)

        w = hash_value >> self.precision

        leading_zeros = self._count_leading_zeros(w) + 1

        self.registers[index] = max(self.registers[index], leading_zeros)

    def _count_leading_zeros(self, w):
        """
        Count the number of leading zero bits in the hash value.

        Args:
            w: Hash value portion to analyze

        Returns:
            Number of leading zeros
        """
        if w == 0:
            return 64 - self.precision

        count = 0
        mask = 1 << (64 - self.precision - 1)

        while (w & mask) == 0 and count < (64 - self.precision):
            count += 1
            mask >>= 1

        return count

    def count(self):
        """
        Estimate the cardinality (number of unique elements).

        Applies bias corrections for small and large cardinalities.

        Returns:
            Estimated count of unique elements
        """
        raw_estimate = self.alpha * (self.m ** 2) / sum(pow(2, -x) for x in self.registers)

        if raw_estimate <= 2.5 * self.m:
            zeros = self.registers.count(0)
            if zeros != 0:
                return self.m * log(self.m / float(zeros))

        if raw_estimate <= (1.0/30.0) * (1 << 32):
            return raw_estimate
        else:
            return -1 * (1 << 32) * log(1 - raw_estimate / (1 << 32))


def load_log_data(file_path):
    """
    Load IP addresses from a JSON-formatted log file.

    Each line in the log file should be a JSON object with a 'remote_addr' field.
    Invalid lines are silently skipped.

    Args:
        file_path: Path to the log file

    Returns:
        List of IP addresses extracted from the log file
    """
    ips = []

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue

                try:
                    log_entry = json.loads(line)
                    if 'remote_addr' in log_entry:
                        ips.append(log_entry['remote_addr'])
                except json.JSONDecodeError:
                    continue

    except FileNotFoundError:
        print(f"Error: File '{file_path}' not found.")
        return []
    except Exception as e:
        print(f"Error reading file: {e}")
        return []

    return ips


def exact_count(ips):
    """
    Count unique IP addresses using exact method (Python set).

    Args:
        ips: List of IP addresses

    Returns:
        Tuple of (unique_count, elapsed_time)
    """
    start_time = time.time()
    unique_ips = len(set(ips))
    elapsed_time = time.time() - start_time
    return unique_ips, elapsed_time


def hyperloglog_count(ips):
    """
    Count unique IP addresses using HyperLogLog approximation.

    Args:
        ips: List of IP addresses

    Returns:
        Tuple of (estimated_count, elapsed_time)
    """
    start_time = time.time()
    hll = HyperLogLog(precision=14)
    for ip in ips:
        hll.add(ip)
    count = hll.count()
    elapsed_time = time.time() - start_time
    return count, elapsed_time


def print_comparison(exact_result, hll_result):
    """
    Print comparison table of exact count vs HyperLogLog results.

    Args:
        exact_result: Tuple of (exact_count, exact_time)
        hll_result: Tuple of (hll_count, hll_time)
    """
    exact_count, exact_time = exact_result
    hll_count, hll_time = hll_result

    print("Comparison results:")
    print(f"{'':27} Exact count   HyperLogLog")
    print(f"Unique elements         {exact_count:14.1f}  {hll_count:11.1f}")
    print(f"Execution time (sec.)   {exact_time:14.2f}  {hll_time:11.1f}")

    if exact_count > 0:
        error_rate = abs(exact_count - hll_count) / exact_count * 100
        print(f"\nHyperLogLog error: {error_rate:.2f}%")


if __name__ == "__main__":
    # Download the log file from:
    # https://drive.google.com/file/d/13NUCSG7l_z2B7gYuQubYIpIjJTnwOAOb/view?usp=sharing
    log_file = "lms-stage-access.log"

    print(f"Loading data from {log_file}...")
    ips = load_log_data(log_file)

    if not ips:
        print("No data loaded. Please ensure the log file exists.")
    else:
        print(f"Loaded {len(ips)} IP addresses.\n")

        exact_result = exact_count(ips)
        hll_result = hyperloglog_count(ips)

        print_comparison(exact_result, hll_result)
