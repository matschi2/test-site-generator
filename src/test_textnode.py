import unittest
from textnode import (
    TextNode,
    TextType,
    split_nodes_delimiter,
    split_nodes,
    extract_markdown_images,
    extract_markdown_links,
    split_nodes_images,
    split_nodes_links,
    text_to_text_nodes,
)


class TestTextNode(unittest.TestCase):

    # --------------------------------------------------------------------------
    # SPLIT NODES
    # --------------------------------------------------------------------------

    def test_split_nodes_delimiter(self):
        node = TextNode(
            "`first code` This is text with a `code block` word `second code`",
            TextType.TEXT,
        )
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE)

        self.assertEqual(
            new_nodes,
            [
                TextNode("first code", TextType.CODE),
                TextNode(" This is text with a ", TextType.TEXT),
                TextNode("code block", TextType.CODE),
                TextNode(" word ", TextType.TEXT),
                TextNode("second code", TextType.CODE),
            ],
        )

    def test_split_nodes_delimiter_nested(self):
        node_a = TextNode("**this is a _big_ text** some kind of header", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node_a], "_", TextType.ITALIC)
        self.assertEqual(
            new_nodes,
            [
                TextNode("**this is a ", TextType.TEXT),
                TextNode("big", TextType.ITALIC),
                TextNode(" text** some kind of header", TextType.TEXT),
            ],
        )

    def test_split_nodes(self):
        node_a = TextNode("**this is a _big_ text** some kind of header", TextType.TEXT)
        node_b = TextNode(
            "header __this *is a big*__ text some kind of header", TextType.TEXT
        )
        new_nodes = split_nodes([node_a, node_b])
        self.assertEqual(
            new_nodes,
            [
                # node_a
                TextNode("this is a ", TextType.BOLD),
                TextNode("big", TextType.ITALIC),
                TextNode(" text", TextType.BOLD),
                TextNode(" some kind of header", TextType.TEXT),
                # node_b
                TextNode("header ", TextType.TEXT),
                TextNode("this ", TextType.BOLD),
                TextNode("is a big", TextType.ITALIC),
                TextNode(" text some kind of header", TextType.TEXT),
            ],
        )

    def test_extract_markdown_images(self):
        matches = extract_markdown_images(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png)"
        )
        self.assertListEqual([("image", "https://i.imgur.com/zjjcJKZ.png")], matches)

    def test_extract_markdown_links(self):
        matches = extract_markdown_links(
            "This is text with an [image](https://i.imgur.com/zjjcJKZ.png)"
        )
        self.assertListEqual([("image", "https://i.imgur.com/zjjcJKZ.png")], matches)

    def test_split_images(self):
        node = TextNode(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png) and another ![second image](https://i.imgur.com/3elNhQu.png)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_images([node])
        self.assertListEqual(
            [
                TextNode("This is text with an ", TextType.TEXT),
                TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(" and another ", TextType.TEXT),
                TextNode(
                    "second image", TextType.IMAGE, "https://i.imgur.com/3elNhQu.png"
                ),
            ],
            new_nodes,
        )

    def test_split_links(self):
        node = TextNode(
            "This is text with an [image](https://i.imgur.com/zjjcJKZ.png) and another [second image](https://i.imgur.com/3elNhQu.png)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_links([node])
        self.assertListEqual(
            [
                TextNode("This is text with an ", TextType.TEXT),
                TextNode("image", TextType.LINK, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(" and another ", TextType.TEXT),
                TextNode(
                    "second image", TextType.LINK, "https://i.imgur.com/3elNhQu.png"
                ),
            ],
            new_nodes,
        )

    # --------------------------------------------------------------------------
    # TEXT TO NODES
    # --------------------------------------------------------------------------

    def test_text_to_textnodes(self):
        text = (
            "This is **text** with an _italic_ word and a `code block` and an "
            "![obi wan image](https://i.imgur.com/fJRm4Vk.jpeg) and a [link](https://boot.dev)"
        )
        new_nodes = text_to_text_nodes(text)
        self.maxDiff = None
        self.assertEqual(
            new_nodes,
            [
                TextNode("This is ", TextType.TEXT),
                TextNode("text", TextType.BOLD),
                TextNode(" with an ", TextType.TEXT),
                TextNode("italic", TextType.ITALIC),
                TextNode(" word and a ", TextType.TEXT),
                TextNode("code block", TextType.CODE),
                TextNode(" and an ", TextType.TEXT),
                TextNode(
                    "obi wan image", TextType.IMAGE, "https://i.imgur.com/fJRm4Vk.jpeg"
                ),
                TextNode(" and a ", TextType.TEXT),
                TextNode("link", TextType.LINK, "https://boot.dev"),
            ],
        )

    def test_text_to_nextnodes(self):
        text = "This is a nested **Link: [link](https://test.test)**"
        new_nodes = text_to_text_nodes(text)
        self.assertEqual(
            new_nodes,
            [
                TextNode("This is a nested ", TextType.TEXT),
                TextNode("Link: ", TextType.BOLD),
                TextNode("link", TextType.LINK, "https://test.test"),
            ],
        )


if __name__ == "__main__":
    unittest.main()
