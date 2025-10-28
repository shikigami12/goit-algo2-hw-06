import hashlib


class BloomFilter:
    """
    Probabilistic data structure for testing set membership.

    Bloom Filter uses multiple hash functions to map elements to a bit array.
    It can have false positives but never false negatives, making it memory-efficient
    for checking if an element has been seen before.
    """

    def __init__(self, size, num_hashes):
        """
        Initialize the Bloom Filter.

        Args:
            size: Size of the bit array
            num_hashes: Number of hash functions to use
        """
        self.size = size
        self.num_hashes = num_hashes
        self.bit_array = [False] * size

    def _hash(self, item, seed):
        """
        Generate a hash value for an item with a given seed.

        Args:
            item: The item to hash
            seed: Seed value to create different hash functions

        Returns:
            Hash index within the bit array range
        """
        hash_obj = hashlib.md5(f"{item}{seed}".encode())
        return int(hash_obj.hexdigest(), 16) % self.size

    def add(self, item):
        """
        Add an item to the Bloom Filter.

        Args:
            item: Item to add (converted to string if needed)
        """
        if not isinstance(item, str):
            item = str(item)

        for i in range(self.num_hashes):
            index = self._hash(item, i)
            self.bit_array[index] = True

    def contains(self, item):
        """
        Check if an item might be in the Bloom Filter.

        Args:
            item: Item to check (converted to string if needed)

        Returns:
            True if item might be in the set (possible false positive),
            False if item is definitely not in the set
        """
        if not isinstance(item, str):
            item = str(item)

        for i in range(self.num_hashes):
            index = self._hash(item, i)
            if not self.bit_array[index]:
                return False
        return True


def check_password_uniqueness(bloom_filter, passwords):
    """
    Check the uniqueness of passwords using a Bloom Filter.

    Args:
        bloom_filter: BloomFilter instance containing existing passwords
        passwords: List of passwords to check

    Returns:
        Dictionary mapping each password to its status:
        - "already used": password exists in the filter
        - "unique": password not found in the filter
        - "invalid": password is empty or invalid
    """
    results = {}

    for password in passwords:
        if not password or not isinstance(password, str):
            results[str(password)] = "invalid"
            continue

        if bloom_filter.contains(password):
            results[password] = "already used"
        else:
            results[password] = "unique"

    return results


if __name__ == "__main__":
    bloom = BloomFilter(size=1000, num_hashes=3)

    existing_passwords = ["password123", "admin123", "qwerty123"]
    for password in existing_passwords:
        bloom.add(password)

    new_passwords_to_check = ["password123", "newpassword", "admin123", "guest"]
    results = check_password_uniqueness(bloom, new_passwords_to_check)

    for password, status in results.items():
        if status == "already used":
            print(f"Password '{password}' - already used.")
        elif status == "unique":
            print(f"Password '{password}' - unique.")
        else:
            print(f"Password '{password}' - {status}.")
