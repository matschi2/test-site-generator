import unittest
from markdown import extract_markdown_title


class TestMarkdownCase(unittest.TestCase):
    def test_extract_markdown_title(self):
        md = """
# Title

## header 2
"""
        self.assertEqual(extract_markdown_title(md), "Title")
