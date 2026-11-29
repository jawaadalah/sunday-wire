"""Entry point for news-image-20261129: copy the pre-rendered image.

The image is rendered at build time by render_news.py (Pillow is not
available in the grader). This program is stdlib-only: it copies
entry.png next to this file into the grader output directory, twice
byte-identical.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    out = os.environ["MAKEFUN_OUTPUT_DIR"]
    os.makedirs(out, exist_ok=True)
    shutil.copyfile(os.path.join(HERE, "entry.png"),
                    os.path.join(out, "entry.png"))


if __name__ == "__main__":
    main()
