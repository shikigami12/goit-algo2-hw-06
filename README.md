# goit-algo2-hw-06

Homework assignment implementing probabilistic data structures: Bloom Filter and HyperLogLog.

## Overview

This repository contains two tasks demonstrating memory-efficient algorithms for set operations:

1. **Task 1**: Password uniqueness checking using Bloom Filter
2. **Task 2**: Cardinality estimation comparison between exact counting and HyperLogLog

## Files

- `task1_bloom_filter.py` - Bloom Filter implementation for password uniqueness verification
- `task2_hyperloglog.py` - HyperLogLog implementation with performance comparison

## Task 1: Bloom Filter for Password Uniqueness

### Description

Implements a Bloom Filter to check if passwords have been used before without storing the actual passwords.

### Features

- `BloomFilter` class with configurable size and hash functions
- Memory-efficient probabilistic set membership testing
- No false negatives (if it says "not used", it's definitely not used)
- Possible false positives (might say "used" when it's not)

### Usage

```python
from task1_bloom_filter import BloomFilter, check_password_uniqueness

# Initialize Bloom Filter
bloom = BloomFilter(size=1000, num_hashes=3)

# Add existing passwords
existing_passwords = ["password123", "admin123", "qwerty123"]
for password in existing_passwords:
    bloom.add(password)

# Check new passwords
new_passwords = ["password123", "newpassword", "admin123", "guest"]
results = check_password_uniqueness(bloom, new_passwords)

for password, status in results.items():
    print(f"Password '{password}' - {status}")
```

### Running

```bash
python task1_bloom_filter.py
```

### Expected Output

```
Password 'password123' - already used.
Password 'newpassword' - unique.
Password 'admin123' - already used.
Password 'guest' - unique.
```

## Task 2: HyperLogLog Cardinality Estimation

### Description

Compares exact counting of unique IP addresses with HyperLogLog approximation algorithm.

### Features

- `HyperLogLog` class with configurable precision
- Exact counting using Python's `set` data structure
- Performance and accuracy comparison
- JSON log file parsing for IP extraction

### Data Source

Download the log file from:
[lms-stage-access.log](https://drive.google.com/file/d/13NUCSG7l_z2B7gYuQubYIpIjJTnwOAOb/view?usp=sharing)

Place the file in the same directory as `task2_hyperloglog.py`.

### Usage

```python
from task2_hyperloglog import HyperLogLog, load_log_data, exact_count, hyperloglog_count

# Load IP addresses from log file
ips = load_log_data("lms-stage-access.log")

# Get exact count
unique_count, exact_time = exact_count(ips)

# Get HyperLogLog estimate
estimated_count, hll_time = hyperloglog_count(ips)
```

### Running

```bash
python task2_hyperloglog.py
```

### Expected Output

```
Loading data from lms-stage-access.log...
Loaded 29553 IP addresses.

Comparison results:
                            Exact count   HyperLogLog
Unique elements                   28.0         28.0
Execution time (sec.)             0.00          0.0

HyperLogLog error: 0.09%
```

## Technical Details

### Bloom Filter

- Uses MD5 hashing with multiple seeds for hash distribution
- Configurable bit array size and number of hash functions
- Space complexity: O(m) where m is the bit array size
- Time complexity: O(k) for add and contains operations, where k is the number of hash functions

### HyperLogLog

- Uses 14-bit precision (16,384 registers) by default
- Implements bias correction for small and large cardinalities
- Standard error rate: ~0.81% for precision 14
- Space complexity: O(m) where m = 2^precision
- Time complexity: O(1) for add, O(m) for count

## Requirements

- Python 3.6+
- Standard library only (no external dependencies)

## License

Educational project for GoIT Algorithm Course.