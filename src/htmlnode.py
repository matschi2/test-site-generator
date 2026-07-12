from __future__ import annotations

import re

from block import (
    CODE_BLOCK_REGEX,
    HEADER_BLOCK_REGEX,
    BlockType,
    block_to_block_type,
    markdown_to_blocks,
)
from textnode import TextNode, TextType, text_to_text_nodes


def text_to_children(text: str) -> list[HTMLNode]:
    text_nodes = text_to_text_nodes(text)
    html_nodes = [text_node_to_html_node(node) for node in text_nodes]
    return html_nodes


def block_to_html_node_heading(block: str) -> HTMLNode:
    match = re.search(HEADER_BLOCK_REGEX, block)
    assert match is not None, "Header block not properly formatted"
    headers, title = match.groups()
    header_weight = len(headers)
    return ParentNode(f"h{header_weight}", children=text_to_children(title))


def block_to_html_node_code(block: str) -> HTMLNode:
    match = re.search(CODE_BLOCK_REGEX, block)
    assert match is not None, "Code block not properly formatted"

    file_type, code = match.groups()
    properties = {"ft": file_type} if file_type else None
    return ParentNode("pre", [LeafNode("code", code, props=properties)])


def block_to_html_node_quote(block: str) -> HTMLNode:
    # without the '>' and convert \n to ' '
    block = " ".join(
        [line.removeprefix("> ").removeprefix(">") for line in block.splitlines()]
    )
    return ParentNode("blockquote", text_to_children(block))


def block_to_html_node_ul(block: str) -> HTMLNode:
    list_items: list[HTMLNode] = [
        ParentNode("li", children=text_to_children(line.removeprefix("- ")))
        for line in block.splitlines()
    ]
    return ParentNode("ul", list_items)


def block_to_html_node_ol(block: str) -> HTMLNode:
    list_items: list[HTMLNode] = [
        # text starts 2 indices after the .
        ParentNode("li", children=text_to_children(line.split(". ")[1]))
        for line in block.splitlines()
    ]
    return ParentNode("ol", list_items)


def block_to_html_node_paragraph(block: str) -> HTMLNode:
    block_without_lf = block.replace("\n", " ")
    return ParentNode("p", children=text_to_children(block_without_lf))


def markdown_to_html_node(markdown: str) -> HTMLNode:
    children: list[HTMLNode] = []
    blocks = markdown_to_blocks(markdown)

    for block in blocks:
        kind = block_to_block_type(block)

        match kind:
            case BlockType.HEADING:
                children.append(block_to_html_node_heading(block))
            case BlockType.CODE:
                children.append(block_to_html_node_code(block))
            case BlockType.QUOTE:
                children.append(block_to_html_node_quote(block))
            case BlockType.LIST_ORDERED:
                children.append(block_to_html_node_ol(block))
            case BlockType.LIST_UNORDERED:
                children.append(block_to_html_node_ul(block))
            case BlockType.PARAGRAPH:
                children.append(block_to_html_node_paragraph(block))
            case _:
                raise ValueError(f"Invalid BlockType: {kind}")

    root = ParentNode("div", children)

    return root


def text_node_to_html_node(t_node: TextNode) -> HTMLNode:
    match t_node.text_type:
        case TextType.TEXT:
            return LeafNode(None, t_node.text)
        case TextType.BOLD:
            return LeafNode("b", t_node.text)
        case TextType.ITALIC:
            return LeafNode("i", t_node.text)
        case TextType.CODE:
            return LeafNode("code", t_node.text)
        case TextType.LINK:
            assert t_node.url is not None
            return LeafNode("a", t_node.text, props={"href": t_node.url})
        case TextType.IMAGE:
            assert t_node.url is not None
            return LeafNode("img", "", props={"src": t_node.url, "alt": t_node.text})


class HTMLNode:
    def __init__(
        self,
        tag: str | None = None,
        value: str | None = None,
        *,
        children: list[HTMLNode] | None = None,
        props: dict[str, str | None] | None = None,
    ) -> None:
        self.tag = tag
        self.value = value
        self.children = children
        self.props = props

    def to_html(self) -> str:
        raise NotImplementedError()

    def props_to_html(self) -> str:
        if self.props is None or len(self.props) == 0:
            return ""

        html_texts = [f'{key}="{val}"' for key, val in self.props.items()]
        return " " + " ".join(html_texts)

    def __repr__(self) -> str:
        return "HTMLNode({}, {}, {}, {})".format(
            self.tag, self.value, self.children, self.props_to_html()
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, HTMLNode):
            return False

        if (
            self.tag != other.tag
            or self.value != other.value
            or self.children != other.children
            or self.props_to_html() != other.props_to_html()
        ):
            return False

        return True


class LeafNode(HTMLNode):
    def __init__(
        self, tag: str | None, value: str, *, props: dict[str, str | None] | None = None
    ) -> None:
        super().__init__(tag=tag, value=value, props=props)

    def to_html(self) -> str:
        if self.value is None:
            raise ValueError()

        if self.tag is None:
            return self.value

        return f"<{self.tag}{self.props_to_html()}>{self.value}</{self.tag}>"


class ParentNode(HTMLNode):
    def __init__(
        self,
        tag: str,
        children: list[HTMLNode],
        *,
        props: dict[str, str | None] | None = None,
    ):
        super().__init__(tag=tag, children=children, props=props)

    def to_html(self) -> str:
        if self.tag is None:
            raise ValueError("ParentNode needs a tag")
        if self.children is None:
            raise ValueError("A ParentNode needs children")

        html_text = f"<{self.tag}{self.props_to_html()}>"
        for child in self.children:
            html_text += child.to_html()

        html_text += f"</{self.tag}>"

        return html_text
