import unittest
from htmlnode import (
    HTMLNode,
    LeafNode,
    ParentNode,
    markdown_to_html_node,
    text_node_to_html_node,
)
from textnode import TextNode, TextType


class TestTextNodeToTHMLNode(unittest.TestCase):
    # --------------------------------------------------------------------------
    # NODES
    # --------------------------------------------------------------------------
    def test_eq(self):
        node = TextNode("This is a text node", TextType.BOLD)
        node2 = TextNode("This is a text node", TextType.BOLD)
        self.assertEqual(node, node2)

    def test_neq(self):
        node = TextNode("This is a text node", TextType.TEXT)
        node2 = TextNode("This is a text node", TextType.BOLD)
        self.assertNotEqual(node, node2)

    def test_eq_link(self):
        node = TextNode("link node", TextType.LINK, "https://test.test")
        node2 = TextNode("link node", TextType.LINK, "https://test.test")
        self.assertEqual(node, node2)

    def test_neq_link(self):
        node = TextNode("link node", TextType.LINK, "https://test.test")
        node2 = TextNode("link node", TextType.IMAGE, "file://img.jpg")
        self.assertNotEqual(node, node2)

    def test_text(self):
        node = TextNode("This is a text node", TextType.TEXT)
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, None)
        self.assertEqual(html_node.value, "This is a text node")

    def test_image(self):
        node = TextNode("caption", TextType.IMAGE, "https://image.jpg")
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, "img")
        self.assertEqual(html_node.value, "")
        self.assertEqual(
            html_node.props, {"src": "https://image.jpg", "alt": "caption"}
        )

    def test_link(self):
        node = TextNode("alt text", TextType.LINK, "https://link.to.something")
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, "a")
        self.assertEqual(html_node.value, "alt text")
        self.assertEqual(html_node.props, {"href": "https://link.to.something"})


class TestHTMLNode(unittest.TestCase):
    def test_eq(self):
        node_a = HTMLNode(
            tag="p", value="test", children=[HTMLNode()], props={"test": "test"}
        )
        node_b = HTMLNode(
            tag="p", value="test", children=[HTMLNode()], props={"test": "test"}
        )
        self.assertEqual(node_a, node_b)

    def test_neq(self):
        node_a = HTMLNode(tag="p", children=[HTMLNode()])
        node_b = HTMLNode(tag="p", value="test", children=[HTMLNode()])
        self.assertNotEqual(node_a, node_b)

    def test_props(self):
        props: dict[str, str | None] = {"test": "test", "test2": "abcd"}
        expectation = ' test="test" test2="abcd"'
        node = HTMLNode(props=props)
        self.assertEqual(node.props_to_html(), expectation)


class TestLeafNode(unittest.TestCase):
    def test_leaf_to_html_p(self):
        node = LeafNode(tag="p", value="Hello, world!")
        self.assertEqual(node.to_html(), "<p>Hello, world!</p>")

    def test_leaf_to_html_h2(self):
        node = LeafNode(tag="h2", value="Hello, world!")
        self.assertEqual(node.to_html(), "<h2>Hello, world!</h2>")

    def test_leaf_to_html_props(self):
        node = LeafNode(tag="p", value="test", props={"bold": "yes"})
        self.assertEqual(node.to_html(), '<p bold="yes">test</p>')


class TestParentNode(unittest.TestCase):
    def test_to_html_with_children(self):
        child_node = LeafNode("span", "child")
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(parent_node.to_html(), "<div><span>child</span></div>")

    def test_to_html_with_grandchildren(self):
        grandchild_node = LeafNode("b", "grandchild")
        child_node = ParentNode("span", [grandchild_node])
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(
            parent_node.to_html(),
            "<div><span><b>grandchild</b></span></div>",
        )

    def test_to_html_with_props(self):
        child_node = LeafNode("span", "child", props={"test": "abcd"})
        parent_node = ParentNode("div", [child_node], props={"abcd": "test"})
        self.assertEqual(
            parent_node.to_html(),
            '<div abcd="test"><span test="abcd">child</span></div>',
        )

    def test_to_html_no_children(self):
        parent_node = ParentNode("div", [])
        self.assertEqual(parent_node.to_html(), "<div></div>")

    def test_to_html_nested_parents(self):
        leaf = LeafNode("b", "test")
        parent_1 = ParentNode("div", [leaf])
        parent_2 = ParentNode("div", [parent_1])
        self.assertEqual(parent_2.to_html(), "<div><div><b>test</b></div></div>")


class TestMarkdownToHTMLNode(unittest.TestCase):
    def test_paragraphs(self):
        md = """
This is **bolded** paragraph
text in a p
tag here

This is another paragraph with _italic_ text and `code` here

"""

        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><p>This is <b>bolded</b> paragraph text in a p tag here</p><p>This is another paragraph with <i>italic</i> text and <code>code</code> here</p></div>",
        )

    def test_codeblock(self):
        md = """
```
This is text that _should_ remain
the **same** even with inline stuff
```
"""

        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><pre><code>This is text that _should_ remain\nthe **same** even with inline stuff\n</code></pre></div>",
        )

    def test_headerblock(self):
        md = "### header **3**"
        html = markdown_to_html_node(md).to_html()
        self.assertEqual(html, "<div><h3>header <b>3</b></h3></div>")

    def test_quoteblock(self):
        md = """
> quote line 1
> quote line 2
"""
        html = markdown_to_html_node(md).to_html()
        self.assertEqual(
            html, "<div><blockquote>quote line 1 quote line 2</blockquote></div>"
        )

    def test_unordered_list_block(self):
        md = """
- list item 1
- list item 2
- list item 3
"""
        html = markdown_to_html_node(md).to_html()
        self.assertEqual(
            html,
            "<div><ul><li>list item 1</li><li>list item 2</li><li>list item 3</li></ul></div>",
        )

    def test_ordered_list_block(self):
        md = """
1. list item 1
2. list item 2
3. list item 3
10. list item 10
"""
        html = markdown_to_html_node(md).to_html()
        self.assertEqual(
            html,
            "<div><ol>"
            "<li>list item 1</li>"
            "<li>list item 2</li>"
            "<li>list item 3</li>"
            "<li>list item 10</li>"
            "</ol></div>",
        )


if __name__ == "__main__":
    unittest.main()
