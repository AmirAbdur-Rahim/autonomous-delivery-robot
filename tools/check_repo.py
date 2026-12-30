"""Offline validation of the model, code and portfolio links."""
import ast
import json
from build_model import model_xml
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as ET

from draw_model import MODEL, OUTPUT, ROOT, render


def check_model():
    assert MODEL.read_text(encoding="utf-8") == model_xml(), "Run python3 tools/build_model.py"
    robot = ET.parse(MODEL).getroot()
    links = {link.attrib["name"] for link in robot.findall("link")}
    joints = robot.findall("joint")
    assert len(links) == 7 and len(joints) == 6
    parents = {}
    for joint in joints:
        parent = joint.find("parent").attrib["link"]
        child = joint.find("child").attrib["link"]
        assert parent in links and child in links and child not in parents, joint.attrib
        parents[child] = parent
        if child.endswith("_wheel_link"):
            assert joint.attrib["type"] == "continuous"
            assert joint.find("axis").attrib["xyz"] == "1 0 0"
        else:
            assert joint.attrib["type"] == "fixed"
    assert links - parents.keys() == {"base_footprint"}
    for link in links:
        visited = set()
        while link in parents:
            assert link not in visited, f"Cycle at {link}"
            visited.add(link)
            link = parents[link]
    assert OUTPUT.read_text(encoding="utf-8") == render(), "Run python3 tools/draw_model.py"
    ET.parse(OUTPUT)
    package = MODEL.parents[1]
    assert ET.parse(package / "package.xml").findtext("name") == package.name
    viewer = (package / "rviz/display.rviz").read_text(encoding="utf-8")
    assert "Fixed Frame: base_footprint" in viewer and "Value: /robot_description" in viewer


def check_docs():
    count = 0
    docs = [ROOT / "README.md"]
    for folder in ("docs", "firmware", "hardware", "ros2", "tests"):
        docs.extend((ROOT / folder).rglob("*.md"))
    for path in docs:
        content = path.read_text(encoding="utf-8")
        links = re.findall(r'\]\(([^)\s]+)\)|(?:src|href)="([^"]+)"', content)
        for md, html in links:
            url = urlsplit(md or html)
            if url.scheme == "https":
                continue
            assert not url.scheme and not url.netloc, url
            dest = (path.parent / unquote(url.path)).resolve() if url.path else path
            assert dest.is_relative_to(ROOT) and dest.is_file(), f"{path.name}: {url.path}"
            if url.fragment and dest.suffix == ".md":
                headings = re.findall(r"^#+ (.+)$", dest.read_text(encoding="utf-8"), re.M)
                ids = {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings}
                assert unquote(url.fragment) in ids, f"Missing heading: {url.fragment}"
            count += 1
    return len(docs), count


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run checks without Python optimization so assertions are enabled.")
    for folder in ("tools", "ros2", "tests"):
        for path in (ROOT / folder).rglob("*.py"):
            ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    check_model()
    report = json.loads((ROOT / "docs/images/testing/map.json").read_text(encoding="utf-8"))
    assert report["input_type"] == "synthetic"
    assert report["wall_checks_passed"] == 4
    assert report["width_cells"] * report["height_cells"] == sum(
        report[k] for k in ("free_cells", "occupied_cells", "unknown_cells"))
    if (ROOT / "archive").exists() or (ROOT / "docs/reports").exists():
        raise ValueError("Private material must stay outside the portfolio repository")
    pages, links = check_docs()
    print("Verified model, diagram, Python syntax and "
          f"{links} local references across {pages} Markdown files.")
