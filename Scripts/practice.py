import os
from pathlib import Path

p = Path(".gitignore")
current_dir = Path.cwd()
root_project_dir = current_dir.parent

os.chdir(root_project_dir)
print(p.exists())