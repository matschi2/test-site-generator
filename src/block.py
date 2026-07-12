from __future__ import annotations

import re
from enum import StrEnum

HEADER_BLOCK_REGEX = r"^(#{1,6}) (.*)$"
CODE_BLOCK_REGEX = r"^`{3}([a-zA-Z]*)\n([\s\S]*\n)`{3}$"
ORDERED_LIST_REGEX = r"^(\d+)\. (.*)$"


def markdown_to_blocks(text: str) -> list[str]:
    blocks = [block.strip() for block in text.split("\n\n") if block.strip() != ""]
    return blocks


def block_to_block_type(text: str) -> BlockType:
    if (_ := re.search(HEADER_BLOCK_REGEX, text)) is not None:
        return BlockType.HEADING

    if (_ := re.search(CODE_BLOCK_REGEX, text)) is not None:
        return BlockType.CODE

    # further checks require checking every line
    lines = text.splitlines()

    is_quote = all([line.startswith(">") or line.startswith("> ") for line in lines])
    if is_quote:
        return BlockType.QUOTE

    is_uol = all([line.startswith("- ") for line in lines])
    if is_uol:
        return BlockType.LIST_UNORDERED

    is_ol = all([re.match(ORDERED_LIST_REGEX, line) is not None for line in lines])
    if is_ol:
        return BlockType.LIST_ORDERED

    return BlockType.PARAGRAPH


class BlockType(StrEnum):
    PARAGRAPH = "paragraph"
    HEADING = "heading"
    CODE = "code"
    QUOTE = "quote"
    LIST_UNORDERED = "unordered_list"
    LIST_ORDERED = "ordered_list"
