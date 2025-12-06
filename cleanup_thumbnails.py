#!/usr/bin/env python3
from pathlib import Path

discovery_dir = Path("music/Discovery")

print("🧹 Cleaning up thumbnail files...")

count = 0
for ext in ['*.webp', '*.jpg', '*.png']:
    for file in discovery_dir.rglob(ext):
        print(f"   Deleting: {file.name}")
        file.unlink()
        count += 1

print(f"\n✅ Removed {count} thumbnail files")
