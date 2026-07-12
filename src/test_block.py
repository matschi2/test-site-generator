import unittest


from block import markdown_to_blocks, block_to_block_type, BlockType


class TestBlock(unittest.TestCase):
    # --------------------------------------------------------------------------
    # MARKDOWN TO BLOCK
    # --------------------------------------------------------------------------

    def test_markdown_to_blocks(self):
        md = """
This is **bolded** paragraph

This is another paragraph with _italic_ text and `code` here
This is the same paragraph on a new line

- This is a list
- with items
"""
        blocks = markdown_to_blocks(md)
        self.assertEqual(
            blocks,
            [
                "This is **bolded** paragraph",
                "This is another paragraph with _italic_ text and `code` here\nThis is the same paragraph on a new line",
                "- This is a list\n- with items",
            ],
        )

    def test_markdown_to_blocks_header(self):
        md = """
# header 1

## header 2

### header 3
"""
        blocks = markdown_to_blocks(md)
        self.assertEqual(
            blocks,
            [
                "# header 1",
                "## header 2",
                "### header 3",
            ],
        )

    def test_markdown_to_block_code(self):
        md = """
This is `inline code`.

and this a full block:

```py
print("echo")
```
"""
        blocks = markdown_to_blocks(md)
        self.assertEqual(
            blocks,
            [
                "This is `inline code`.",
                "and this a full block:",
                '```py\nprint("echo")\n```',
            ],
        )

    # --------------------------------------------------------------------------
    # MARKDOWN TO BLOCK
    # --------------------------------------------------------------------------
    def test_block_to_block_type_header(self):
        cases = {
            "# header": BlockType.HEADING,
            "## header": BlockType.HEADING,
            "### header": BlockType.HEADING,
            "#### header": BlockType.HEADING,
            "##### header": BlockType.HEADING,
            "###### header": BlockType.HEADING,
            "####### header": BlockType.PARAGRAPH,
        }
        for block, expected in cases.items():
            self.assertEqual(block_to_block_type(block), expected)

    def test_block_to_block_type_code(self):
        block = '```py\necho("print")\n```'
        kind = block_to_block_type(block)
        self.assertEqual(kind, BlockType.CODE)

    def test_block_to_block_type_quote(self):
        block = "> line1\n> line2"
        kind = block_to_block_type(block)
        self.assertEqual(kind, BlockType.QUOTE)

    def test_block_to_block_type_uol(self):
        block = "- line 1\n- line 2"
        kind = block_to_block_type(block)
        self.assertEqual(kind, BlockType.LIST_UNORDERED)

    def test_block_to_block_type_ol(self):
        block = "1. line1\n2. line2\n3. line3"
        kind = block_to_block_type(block)
        self.assertEqual(kind, BlockType.LIST_ORDERED)


if __name__ == "__main__":
    unittest.main()
