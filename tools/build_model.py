"""Generate the visual URDF from the dimensions documented in hardware/README.md."""
from pathlib import Path
from math import pi
import xml.etree.ElementTree as ET

DEST = Path(__file__).resolve().parents[1] / "ros2/gadr_description/urdf/rover.urdf"
TRACK, WHEELBASE, RADIUS = 0.280, 0.190, 0.060
DECK_Z = 0.045


def vector(values):
    return " ".join(f"{value:.12g}" for value in values)


def model_xml():
    root = ET.Element("robot", name="delivery_rover")
    ET.SubElement(root, "link", name="base_footprint")

    def component(name, parent, xyz, shape, dimensions, wheel=False):
        frame = f"{name}_link"
        link = ET.SubElement(root, "link", name=frame)
        visual = ET.SubElement(link, "visual")
        if wheel:
            ET.SubElement(visual, "origin", xyz="0 0 0", rpy=vector((0, pi / 2, 0)))
        elif name == "base":
            ET.SubElement(visual, "origin", xyz="0 0 0.0275")
        geom = ET.SubElement(visual, "geometry")
        ET.SubElement(geom, shape, dimensions)
        finish = ET.SubElement(visual, "material", name=f"{name}_finish")
        ET.SubElement(finish, "color", rgba="0 0 0 1" if name == "base" else "1 1 1 1")
        joint = ET.SubElement(root, "joint", name=f"{name}_joint",
                              type="continuous" if wheel else "fixed")
        ET.SubElement(joint, "parent", link=parent)
        ET.SubElement(joint, "child", link=frame)
        ET.SubElement(joint, "origin", xyz=vector(xyz))
        if wheel:
            ET.SubElement(joint, "axis", xyz="1 0 0")

    component("base", "base_footprint", (0, 0, DECK_Z), "box", {"size": "0.2 0.253 0.055"})
    component("lidar", "base_link", (-0.047, 0.065, 0.125), "cylinder",
              {"length": "0.02", "radius": "0.035"})
    # Forward is +Y and right is +X in the team coordinate system.
    for end, y in (("f", WHEELBASE / 2), ("b", -WHEELBASE / 2)):
        for side, x in (("l", -TRACK / 2), ("r", TRACK / 2)):
            component(f"{end}{side}_wheel", "base_link", (x, y, RADIUS - DECK_Z),
                      "cylinder", {"length": "0.07", "radius": str(RADIUS)}, wheel=True)
    ET.indent(root)
    return ET.tostring(root, encoding="unicode", xml_declaration=True) + "\n"


if __name__ == "__main__":
    DEST.parent.mkdir(parents=True, exist_ok=True)
    DEST.write_text(model_xml(), encoding="utf-8")
