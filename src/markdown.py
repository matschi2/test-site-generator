from pathlib import Path

from htmlnode import markdown_to_html_node


def extract_markdown_title(markdown: str) -> str:
    for line in markdown.splitlines():
        if line.startswith("# "):
            return line.split("# ")[1].strip()

    raise ValueError("No markdown title found in document")


def generate_page(
    from_path: Path | str,
    template_path: Path | str,
    dest_path: Path | str,
    html_base_path: str,
) -> None:
    print(f"Generating page from {from_path} to {dest_path} using {template_path}")

    with open(from_path, "r") as f:
        markdown = f.read()
    with open(template_path, "r") as f:
        template = f.read()

    html_text = markdown_to_html_node(markdown).to_html()
    title = extract_markdown_title(markdown)

    output_text = (
        template.replace("{{ Title }}", title)
        .replace("{{ Content }}", html_text)
        .replace('href="/', f'href="{html_base_path}')
        .replace('src="/', f'src="{html_base_path}')
    )

    with open(dest_path, "w") as f:
        f.write(output_text)
