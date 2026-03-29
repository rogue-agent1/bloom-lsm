#!/usr/bin/env python3
"""Bloom filter + LSM — optimizing point lookups."""
import hashlib, math, sys, random

class BloomFilter:
    def __init__(self, n=1000, fp=0.01):
        self.size = max(1, int(-n * math.log(fp) / (math.log(2)**2)))
        self.k = max(1, int(self.size / n * math.log(2)))
        self.bits = bytearray(self.size)
    def add(self, key):
        for i in range(self.k):
            h = int(hashlib.sha256(f"{i}:{key}".encode()).hexdigest(), 16) % self.size
            self.bits[h] = 1
    def maybe_contains(self, key):
        return all(self.bits[int(hashlib.sha256(f"{i}:{key}".encode()).hexdigest(), 16) % self.size] for i in range(self.k))

class Level:
    def __init__(self, data):
        self.data = dict(data)
        self.bloom = BloomFilter(max(len(data), 1))
        for k in self.data: self.bloom.add(k)
        self.disk_reads = 0
    def get(self, key):
        if not self.bloom.maybe_contains(key):
            return None, False  # bloom says no
        self.disk_reads += 1
        return self.data.get(key), True  # had to check disk

if __name__ == "__main__":
    n = 10000
    level = Level({f"key-{i}": f"val-{i}" for i in range(n)})
    hits = misses = bloom_saved = 0
    for i in range(20000):
        key = f"key-{i}"
        val, checked_disk = level.get(key)
        if val is not None: hits += 1
        else: misses += 1
        if not checked_disk: bloom_saved += 1
    print(f"Bloom-filtered LSM level ({n} keys):")
    print(f"  Hits: {hits}, Misses: {misses}")
    print(f"  Disk reads avoided by bloom: {bloom_saved}")
    print(f"  Actual disk reads: {level.disk_reads}")
    print(f"  Bloom savings: {bloom_saved*100//(hits+misses)}%")
