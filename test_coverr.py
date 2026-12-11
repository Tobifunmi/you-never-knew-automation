# test_coverr.py
from pathlib import Path
from engines import footage

out = Path("tmp_coverr_test.mp4")
result = footage._download_from_coverr("ocean waves", set(), out, relevance_terms=None)
print(result)