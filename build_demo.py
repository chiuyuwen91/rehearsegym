"""python build_demo.py data/labels_draft.csv   -> demo.html (open it from this folder)"""
import sys

from frontend.demo_page import build

print(build(sys.argv[1] if len(sys.argv) > 1 else "labels.csv"))
