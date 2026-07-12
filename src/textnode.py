from __future__ import annotations
from typing import Literal
import re

from enum import StrEnum

# IMAGE_REGEX = r"(?<!!)\[(.*)\]\((.*)\)"
# LINK_REGEX = r"!\[(.*)\]\((.*)\)"
IMAGE_REGEX = r"!\[([^\[\]]*)\]\(([^\(\)]*)\)"
LINK_REGEX = r"(?<!!)\[([^\[\]]*)\]\(([^\(\)]*)\)"


def text_to_text_nodes(text: str) -> list[TextNode]:
    new_nodes = [TextNode(line, TextType.TEXT) for line in text.splitlines()]
    new_nodes = split_nodes(new_nodes)
    new_nodes = split_nodes_images(new_nodes)
    new_nodes = split_nodes_links(new_nodes)
    return new_nodes


def split_nodes(old_nodes: list[TextNode]) -> list[TextNode]:
    new_nodes: list[TextNode] = []

    for old in old_nodes:
        converted_nodes = [old]

        # FIXME: Putting nested takes like ** bold *cursive*** results in an error, because the
        # trailing * gets pushed into the next TextNode, so the two *'s of cursive are in different
        # strings, probably not easiyl fixable with simply using `"string".split()`

        # the order of TextType is important here, as bold ** should be check before italic *
        for text_type in TextType:
            for delimiter in text_type.delimiters:
                # overwrite converted_nodes every loop to ensure the correct order
                converted_nodes = split_nodes_delimiter(
                    converted_nodes, delimiter, text_type
                )

        new_nodes.extend(converted_nodes)

    return new_nodes


def split_nodes_delimiter(
    old_nodes: list[TextNode], delimiter: str, text_type: TextType
) -> list[TextNode]:
    new_nodes: list[TextNode] = []

    for old in old_nodes:
        parent_type = old.text_type

        if delimiter not in old.text:
            new_nodes.append(old)
            continue

        if old.text.count(delimiter) % 2 != 0:
            raise ValueError("Missing closing delimiter")

        sections = old.text.split(delimiter)
        new_nodes.extend(
            TextNode(section, parent_type if i % 2 == 0 else text_type)
            for i, section in enumerate(sections)
            if section != ""
        )

    return new_nodes


def split_nodes_delimiter_official(
    old_nodes: list[TextNode], delimiter: str, text_type: TextType
) -> list[TextNode]:
    new_nodes = []
    for old_node in old_nodes:
        if old_node.text_type != TextType.TEXT:
            new_nodes.append(old_node)
            continue
        split_nodes = []
        sections = old_node.text.split(delimiter)
        if len(sections) % 2 == 0:
            raise ValueError("invalid markdown, formatted section not closed")
        for i in range(len(sections)):
            if sections[i] == "":
                continue
            if i % 2 == 0:
                split_nodes.append(TextNode(sections[i], TextType.TEXT))
            else:
                split_nodes.append(TextNode(sections[i], text_type))
        new_nodes.extend(split_nodes)
    return new_nodes


def extract_markdown_images(text: str) -> list[tuple[str, str]]:
    return re.findall(IMAGE_REGEX, text)


def extract_markdown_links(text: str) -> list[tuple[str, str]]:
    return re.findall(LINK_REGEX, text)


def split_node_url(
    old_nodes: list[TextNode], kind: Literal[TextType.IMAGE] | Literal[TextType.LINK]
) -> list[TextNode]:
    new_nodes: list[TextNode] = []

    for old in old_nodes:
        if old.text_type in (TextType.CODE, TextType.IMAGE, TextType.LINK):
            new_nodes.append(old)
            continue

        original_text = old.text

        urls: list[tuple[str, str]]
        if kind == TextType.IMAGE:
            urls = extract_markdown_images(old.text)
        else:
            urls = extract_markdown_links(old.text)

        for caption, link in urls:
            split_text = ("" if kind == TextType.LINK else "!") + f"[{caption}]({link})"
            before_image, rest = original_text.split(split_text, maxsplit=1)
            new_nodes.extend(
                [
                    TextNode(before_image, old.text_type),
                    TextNode(caption, kind, url=link),
                ]
            )
            original_text = rest

        if original_text != "":
            new_nodes.append(TextNode(original_text, old.text_type))

    return new_nodes


def split_nodes_images(old_nodes: list[TextNode]) -> list[TextNode]:
    return split_node_url(old_nodes, TextType.IMAGE)


def split_nodes_links(old_nodes: list[TextNode]) -> list[TextNode]:
    return split_node_url(old_nodes, TextType.LINK)


class TextType(StrEnum):
    TEXT = "text"
    BOLD = "bold"
    ITALIC = "italic"
    CODE = "code"
    LINK = "link"
    IMAGE = "image"

    @property
    def delimiters(self) -> list[str]:
        match self:
            case TextType.BOLD:
                return ["**", "__"]
            case TextType.ITALIC:
                return ["*", "_"]
            case TextType.CODE:
                return ["`"]
            case _:
                return []

    @classmethod
    def get_all_delimiters(cls) -> list[str]:
        delimiters: list[str] = []
        for kind in cls:
            delimiters.extend(kind.delimiters)
        return delimiters


class TextNode:
    def __init__(self, text: str, kind: TextType, url: str | None = None) -> None:
        self.text = text
        self.text_type = kind
        self.url = url

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, TextNode):
            return False
        if self.text != other.text:
            return False
        if self.text_type != other.text_type:
            return False
        if self.url != other.url:
            return False
        return True

    def __repr__(self) -> str:
        return "TextNode({}, {}, {})".format(self.text, self.text_type.value, self.url)
