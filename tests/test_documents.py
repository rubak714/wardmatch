import re
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
PAGES = [ROOT / "README.md", ROOT / "SECURITY.md", *(ROOT / "docs").glob("*.md")]


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.name)
def test_every_link_to_a_file_works(page):
    text = page.read_text(encoding="utf-8")
    links = re.findall(r"\]\(([^)#\s]+)[^)]*\)", text)
    for link in links + re.findall(r'(?:href|src)="([^"#]+)', text):
        if not link.startswith("http"):
            assert (page.parent / link).exists(), link


def test_every_jump_in_the_readme_works():
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    titles = re.findall(r"^##+ (.+)$", text, flags=re.M)
    anchors = {re.sub(r"[^\w\s-]", "", t.lower()).replace(" ", "-") for t in titles}
    for jump in re.findall(r"\]\(#([^)]+)\)", text):
        assert jump.replace("%EF%B8%8F", "") in anchors, jump


def test_all_tables_in_the_readme_have_the_same_width():
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    heads = [row for row in re.findall(r"<tr>.*</tr>", text) if "<th" in row]
    assert heads
    for head in heads:
        assert sum(map(int, re.findall(r'<th width="(\d+)"', head))) == 840, head
