"""Draw the top projection of the rover at zero joint angles, in millimetres."""
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / "ros2/gadr_description/urdf/rover.urdf"
OUTPUT = ROOT / "docs/images/model/plan.svg"


def mm(element, attribute):
    return [round(float(v) * 1000, 3) for v in element.attrib[attribute].split()]


def render():
    robot = ET.parse(MODEL).getroot()
    geometry = {link.get("name"): link.find("visual/geometry") for link in robot.findall("link")}
    points = {j.find("child").get("link"): mm(j.find("origin"), "xyz")[:2]
              for j in robot.findall("joint")}
    # On the page, right is +X and up is +Y, as in the team sketch.
    cx, cy, scale = 382, 408, 1.68
    chassis_w, chassis_h, _ = mm(geometry["base_link"].find("box"), "size")
    wheelbase = points["fr_wheel_link"][1] - points["br_wheel_link"][1]
    track = points["fr_wheel_link"][0] - points["fl_wheel_link"][0]
    lidar_x, lidar_y = points["lidar_link"]
    radius, = mm(geometry["lidar_link"].find("cylinder"), "radius")
    x1, x2 = cx - track * scale / 2, cx + track * scale / 2
    y1, y2 = cy - wheelbase * scale / 2, cy + wheelbase * scale / 2
    lx, ly = cx + lidar_x * scale, cy - lidar_y * scale
    parts = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="800" height="800" viewBox="0 0 800 800">
<title>Team 16 rover, top view from the visual model</title>
<desc>Model track {track:g} mm, wheelbase {wheelbase:g} mm. LiDAR {abs(lidar_x):g} mm left and {lidar_y:g} mm forward of the chassis origin.</desc>
<defs>
  <pattern id="grid" width="42" height="42" patternUnits="userSpaceOnUse">
    <path d="M42 0H0V42" fill="none" stroke="#DCE4E8" stroke-width="1.2"/>
  </pattern>
</defs>
<rect width="800" height="800" fill="#F6F9FA"/>
<rect width="800" height="800" fill="url(#grid)"/>
<g font-family="Arial, sans-serif" text-anchor="middle" fill="#172F40" font-size="29">
<rect x="{cx-chassis_w*scale/2:g}" y="{cy-chassis_h*scale/2:g}" width="{chassis_w*scale:g}" height="{chassis_h*scale:g}" fill="#D6E4EA" stroke="#29465A" stroke-width="3"/>''']
    for name, (x, y) in points.items():
        if not name.endswith("_wheel_link"):
            continue
        cylinder = geometry[name].find("cylinder")
        w = mm(cylinder, "length")[0] * scale
        h = 2 * mm(cylinder, "radius")[0] * scale
        u, v = cx + x * scale, cy - y * scale
        parts.append(f'''<rect x="{u-w/2:g}" y="{v-h/2:g}" width="{w:g}" height="{h:g}" fill="#243B4B"/>
<path d="M{u-w/2:g} {v:g}h{w:g} M{u:g} {v-h/2:g}v{h:g}" stroke="#8AA6B7" stroke-width="2" stroke-dasharray="7 6"/>''')
    parts.append(f'''<g stroke="#476575" stroke-width="2.5" fill="none">
<path d="M{x1:g} 138V76 M{x2:g} 138V76 M{x1:g} 92H{x2:g} M683 {y1:g}H745 M683 {y2:g}H745 M727 {y1:g}V{y2:g}"/>
<path d="M{x1-8:g} 100l16 -16 M{x2-8:g} 100l16 -16 M719 {y1+8:g}l16 -16 M719 {y2+8:g}l16 -16"/>
</g>
<text x="{cx}" y="65" font-weight="bold">{track:g} mm track</text>
<text transform="translate(767 {cy}) rotate(-90)" font-size="26">{wheelbase:g} mm wheelbase</text>
<path d="M{cx} 637V149m-11 15l11 -15l11 15 M203 {cy}H560" fill="none" stroke="#426478" stroke-width="2" stroke-dasharray="9 6"/>
<circle cx="{cx}" cy="{cy}" r="6" fill="#29465A"/>
<text x="{cx+32}" y="158" font-size="24">+Y</text>
<text x="521" y="{cy-13}" font-size="24">+X</text>
<circle cx="{lx:g}" cy="{ly:g}" r="{radius*scale:g}" fill="#007C72" stroke="#085E59" stroke-width="3"/>
<circle cx="{lx:g}" cy="{ly:g}" r="7" fill="#E7FFFA"/>
<path d="M{lx+12:g} {ly:g}H411" stroke="#007C72" stroke-width="3"/>
<text x="469" y="{ly+9:g}" fill="#005E59" font-weight="bold">LiDAR</text>
<rect x="240" y="471" width="284" height="94" rx="4" fill="#D6E4EA"/>
<text x="{cx}" y="507" font-weight="bold">{chassis_w:g} × {chassis_h:g} mm</text>
<text x="{cx}" y="544" font-size="26">Chassis</text>
<text x="{cx}" y="750" fill="#466476" font-size="24" letter-spacing="3">BOT 16  /  URDF PLAN VIEW</text>
</g>
</svg>''')
    return "\n".join(parts) + "\n"


if __name__ == "__main__":
    OUTPUT.write_text(render(), encoding="utf-8")
