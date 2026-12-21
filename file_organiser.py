#!/usr/bin/env python3
"""
File Organiser: Organises files into folders in the source-directory
Example: python file_organiser.py --dry-run ~/Documents
"""
import argparse
import shutil
import sys
from pathlib import Path

EXTENSIONS = {
    "documents": [".pdf", ".docx", ".txt", ".md"],
    "images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff"],
    "videos": [".mp4", ".avi", ".mov", ".mkv", ".wmv", ".flv"],
    "audio": [".mp3", ".wav", ".ogg", ".flac", ".m4a"],
    "archives": [".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz"],
    "code": [".py", ".c", ".cpp", ".java", ".cs", ".js", ".ts", ".rb", ".go", ".php"],
}

def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Organises files into folders in the source-directory")
    parser.add_argument("source_directory",
                        help="The directory containing the files to organise")
    parser.add_argument("--dry-run", action="store_true",
                        help="Perform a dry run without moving any files")

    parsed_args = parser.parse_args()
    return parsed_args

def organise_folders(directory: Path, dry_run: bool = True):
    """Function to organize files into folders in the source-directory"""
    moved = 0
    directory = Path(directory).expanduser()
    if not directory.is_dir():
        print(f"Error: '{directory}' is not a valid directory", file=sys.stderr)
        return False

    # Loop through each file in the directory
    for item in directory.iterdir():
        if item.is_dir() or item.name.startswith("."):
            continue
        ext = item.suffix.lower()
        destination_folder = "Others"

        for category, extensions in EXTENSIONS.items():
            if ext in extensions:
                destination_folder = category
                break

        target_folder = directory / destination_folder # e.g. - Documents/Others
        target_folder.mkdir(exist_ok=True)

        # Handling duplicate filenames
        destination_path = target_folder / item.name # e.g. - Documents/Others/name.pdf
        counter = 1
        while destination_path.exists():
            destination_path = target_folder / f"{item.stem} ({counter}){ext}"
            counter += 1

        # Actually moving the file
        if not dry_run:
            shutil.move(item, destination_path)
            print(f"Moved '{item.name}' to '{destination_path}'")
        else:
            print(f"Dry run: Would move '{item.name}' to '{destination_path}'")
        moved += 1

    print(f"Total files moved: {moved}")
    return True



def main() -> int:
    args = parse_arguments()

    if organise_folders(args.source_directory, args.dry_run):
        return 0
    else:
        return 1

if __name__ == "__main__":
    sys.exit(main())



