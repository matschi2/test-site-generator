import os
import shutil
import sys
from pathlib import Path

from markdown import generate_page

base_path = "/"
if len(sys.argv) > 1:
    base_path = sys.argv[1]

public_dir = (Path.cwd() / "docs").absolute()
static_dir = (Path.cwd() / "static").absolute()
content_dir = (Path.cwd() / "content").absolute()


def copy_file_tree_into(path: Path, target: Path) -> None:
    if not os.path.exists(target):
        os.mkdir(target)

    items = os.listdir(path)
    for item in items:
        src_path = path / item
        trg_path = target / item
        if os.path.isfile(src_path):
            shutil.copy(src_path, trg_path)
        if os.path.isdir(src_path):
            copy_file_tree_into(src_path, trg_path)


def generate_file_tree(path: Path, target: Path, html_base_path: str) -> None:
    if not os.path.exists(target):
        os.mkdir(target)

    items = os.listdir(path)
    for item in items:
        src_path = path / item
        trg_path = target / item
        if os.path.isfile(src_path):
            generate_page(
                src_path,
                Path.cwd() / "template.html",
                trg_path.with_suffix(".html"),
                html_base_path,
            )
            shutil.copy(src_path, trg_path)
        if os.path.isdir(src_path):
            generate_file_tree(src_path, trg_path, html_base_path)


if os.path.exists(public_dir):
    shutil.rmtree(public_dir)

copy_file_tree_into(static_dir, public_dir)
generate_file_tree(content_dir, public_dir, base_path)
