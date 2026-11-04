#!/usr/bin/env python3
import os

# Naglowek HTTP i pusta linia
print("Content-Type: text/plain; charset=utf-8")
print()

# Wypisanie tozsamosci procesu
print(f"UID: {os.geteuid()}, GID: {os.getegid()}")
print("-" * 30)

print("Plik: /lab-data/ogolny.txt")
try:
    with open("/lab-data/ogolny.txt", "r") as f:
        print(f.read().strip())
except Exception as e:
    print(f"Brak dostepu: {e}")

print("-" * 30)

print("Plik: /lab-data/poufny.txt")
try:
    with open("/lab-data/poufny.txt", "r") as f:
        print(f.read().strip())
except Exception as e:
    print(f"Brak dostepu: {e}")