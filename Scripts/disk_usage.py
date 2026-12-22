#!/usr/bin/env python3
"""
Disk Usage Reporter:
Finds the disk usage (stats) of the current user and finds the largest files.
"""

import argparse
import os
import shutil
from pathlib import Path


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Finds the disk usage of the current user")
    parser.add_argument("--path", default=".",
        help="The path to the directory to check (. for windows, and / for linux or Mac)")  # noqa: E501
    parser.add_argument("-f", action="store_true",
        help="Finds the largest files  in the directory")
    return parser.parse_args()

def disk_usage_report(path):
    path_obj = Path(path).expanduser()
    total, used, free = shutil.disk_usage(path_obj)

    # Convert to GiB
    gib = 1024 ** 3
    percent_used = (used / total) * 100
    print(f"Total: {total / gib:.2f} GiB")
    print(f"Used:  {used / gib:.2f} GiB ({percent_used:.1f}%)")
    print(f"Free:  {free / gib:.2f} GiB")


def get_largest_files(dir: str, top_n: int = 10) -> list[tuple[Path, int]]:
    directory = Path(dir).expanduser()
    if not directory.is_dir():
        print(f"Error: '{directory}' is not a valid directory.")
        return []

    files = []
    for root, _, filenames in os.walk(directory):
        for filename in filenames:
            file_path = Path(root) / filename
            try:
                if file_path.is_file():
                    size = file_path.stat().st_size
                    files.append((file_path, size))
            except (OSError, PermissionError):
                continue

    if not files:
        print(f"No files found in '{directory}'.")
        return []

    files.sort(key=lambda x: x[1], reverse=True)
    top_files = files[:top_n]

    print(f"\nTop {min(top_n, len(top_files))} largest files in '{directory}':")
    for rank, (file_path, size) in enumerate(top_files, start=1):
        if size >= 1024 ** 3:
            size_str = f"{size / (1024 ** 3):.2f} GiB"
        elif size >= 1024 ** 2:
            size_str = f"{size / (1024 ** 2):.2f} MiB"
        elif size >= 1024:
            size_str = f"{size / 1024:.2f} KiB"
        else:
            size_str = f"{size} B"
        print(f"{rank:2d}. {file_path} ({size_str})")

    return top_files


def main():
    args = parse_arguments()
    disk_usage_report(args.path)
    if args.f:
        get_largest_files(args.path)


if __name__ == "__main__":
    main()

