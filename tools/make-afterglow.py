"""Draw the two Afterglow editions. All geometry and colors live in this file."""
from pathlib import Path
from random import Random
from math import sin, cos, radians

OUT = Path(__file__).resolve().parents[1] / "docs/assets"
W, H = 1600, 800
SUN_X = 870


def gradient(name, colors):
    stops = "".join(f'<stop offset="{pct}%" stop-color="#{hexcode}"/>' for pct, hexcode in colors)
    return f'<linearGradient id="{name}" x2="0%" y2="100%">{stops}</linearGradient>'


def observatory(light):
    """A consistent tilt, alternating lit and shadowed halves and three satellites."""
    ink = "#184363" if light else "#C6E9FF"
    back, front = [], []
    for i, (radius, height, angle) in enumerate([(265, 74, 23), (376, 100, 314), (425, 130, 240)]):
        for side, layer in enumerate((back, front)):
            arc = f"M{-radius} 0A{radius} {height} 0 0 {1 - side} {radius} 0"
            layer.append(f'<path d="{arc}" stroke="{ink}" stroke-width="{2+i*.35}" '
                         f'opacity="{.48 if not side else .9}" fill="none"/>')
        x, y = radius*cos(radians(angle)), height*sin(radians(angle))
        r = (13, 22, 11)[i]
        satellite = (f'<g transform="translate({x:.2f} {y:.2f})">'
                     f'<circle r="{r+8}" stroke="{ink}" stroke-width="1.8" opacity=".65" fill="none"/>'
                     f'<circle r="{r}" fill="url(#planet)"/></g>')
        (front if y >= 0 else back).append(satellite)
    defs = ('<defs><radialGradient id="planet" cx="30%" cy="25%" r="75%">'
            '<stop stop-color="#FFEECC"/><stop offset=".5" stop-color="#FFAD65"/>'
            '<stop offset="1" stop-color="#C7420B"/></radialGradient></defs>')
    def tilted(paths):
        return '<g transform="translate(870 315) rotate(-22)">' + ''.join(paths) + '</g>'
    return defs + tilted(back), tilted(front)


def contour_field(light):
    """Draw successive elevation lines, occluding distant ridges at each pass."""
    tones = (["#5891AA","#44799E","#295779","#113854","#062037"] if light
             else ["#456481","#2F5276","#173B62","#09203F","#05122B"])
    layers = []
    for i, base in enumerate(tones):
        coords = []
        for x in range(0, W + 1, 8):
            u = (x-870)/570
            y = 474 + i*75 - 275*abs(u) + 35*sin(7*u+i*1.6) + 17*cos(13*u+i) + 12*sin(23*u-2*i)
            coords.append((x, y))
        outline = ' '.join(f'{x} {y:.1f}' for x,y in coords)
        layers.append(f'<path d="M{outline}V820H0Z" fill="{base}"/>')
        for j in range(20):
            points = ' '.join(f'{x} {y+j*8+(j*.95)*sin(x/88+i):.1f}' for x,y in coords)
            color = "#FFC084" if j == 0 else "#A8DCFF"
            thickness = 2.8 if j % 6 == 0 else 1.25
            layers.append(f'<path d="M{points}" stroke="{color}" stroke-width="{thickness}" '
                          f'opacity="{.89 if j == 0 else .46}" fill="none"/>')
    return "".join(layers)


def flock(treatment):
    """Backlit geese. Keep the near wing, neck and tail legible at banner sizes."""
    if treatment in ("orbit", "contour"):
        return ""
    # Each contour includes both wings and the body. Coordinates refer to
    # the 1600 by 800 master before the optical scale for each bird.
    rise = (
        "M-21 0l2-1q2-2 4 0l10 .5Q-9-5-8-9l-4-9 4 3-1-3 4 4-1-3"
        "Q0-13 0-8l2 5Q6-5 9-10l9-5-3 4 5-2-6 5Q12-3 7 0l9 1-8 2"
        "Q0 7-5 1l-11-.4Z"
    )
    bank = (
        "M-22 0l4-1.6q2-2 5 0L-5-1Q-8-5-14-7l6 1-2-2Q-3-7 1-3"
        "Q6-4 8-9l7-6-2 4 5-3-3 4 4-2-6 8-6 5 8 1-8 1Q1 7-5 1l-10-.4Z"
    )
    glide = (
        "M-23 0l4-1.5q2-2 5 0l8 .5Q-13-9-20-9l5-1Q-7-9 1-3"
        "Q9-4 13-7l9-1-4 2 8-1-9 4-9 4 8 1-8 1Q1 7-6 1l-11-.5Z"
    )
    dip = (
        "M-21-1l3-1.5q2-2 5 0L-4-2Q2-6 8-3l9 1 7 4-8-1 5 3-12-2"
        "L5 2Q0 4-3 10l-8 4 3-4-5 2 5-8 4-3-10-1Z"
    )
    turn = (
        "M-19 0l3-1.5q2-2 5 0l7 .5Q-9-4-13-12l4 2-1-3 6 4 5 6"
        "Q6-7 7-12l5-6 0 4 4-3-3 8-6 9 9 2-8 1Q0 7-5 1l-10-.5Z"
    )
    birds = [(1165, 192, 1.08, rise), (1195, 153, .76, bank), (1128, 142, .66, glide),
             (1209, 204, .70, turn), (1092, 185, .76, dip)]
    if treatment == "flow":
        birds = [(1028, 119, .86, rise), (1073, 141, .64, bank), (997, 91, .54, glide)]
    paths = "".join(
        f'<path transform="translate({x} {y}) scale({size})" d="{shape}"/>'
        for x, y, size, shape in birds
    )
    return f'<g class="birds" fill="#10273E">{paths}</g>'


def landscape(light, treatment=None):
    rng = Random(263)
    sky = ("84BFE1", "E2EFF4", "FFE1AE") if light else ("040B19", "1F547A", "FFAA6F")
    water = ("FFDDAB", "71B6DB", "1D5279") if light else ("E28C62", "2A5B7D", "06132C")
    peaks = ("A1B4C0", "6997B3", "40779E", "235B82", "133A5C", "0B2641") if light else (
        "926775", "544968", "273E62", "102C4C", "091B35", "030C1C")
    sun = ("FF9634", "F04C10") if light else ("FFDA86", "FF5911")
    if treatment == "orbit":
        sky = ("91ACD8", "C9D9F4", "FFD7AB") if light else ("02041C", "242D5B", "E38376")
    if treatment == "contour":
        sky = ("AAD9E7", "F1EDDE", "FFB272") if light else ("011021", "11496B", "F99052")
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="800" viewBox="0 0 1600 800" '
        'role="img" aria-label="Afterglow. A striped sun reflects between six alpine ridgelines.">',
        '<defs>', gradient("sky", [(0, sky[0]), (52, sky[1]), (100, sky[2])]),
        gradient("lake", [(0, water[0]), (32, water[1]), (100, water[2])]),
        gradient("disc", [(0, sun[0]), (100, sun[1])]),
        '<radialGradient id="aura"><stop stop-color="#ffba68"/><stop offset=".5" stop-color="#f06e2b" '
        'stop-opacity=".42"/><stop offset="1" stop-color="#f06e2b" stop-opacity="0"/></radialGradient>',
        '<radialGradient id="wake"><stop stop-color="#FFBF6B"/><stop offset=".42" stop-color="#F06E2B" '
        'stop-opacity=".6"/><stop offset="1" stop-color="#F06E2B" stop-opacity="0"/></radialGradient>',
        '<clipPath id="stripes"><rect x="620" y="105" width="500" height="197"/>' +
        ''.join(f'<rect x="620" y="{305+i*19}" width="500" height="{15-i*.85:g}"/>' for i in range(11)) +
        '</clipPath></defs>',
        '<rect width="1600" height="501" fill="url(#sky)"/>',
        '<ellipse cx="870" cy="337" rx="612" ry="410" fill="url(#aura)" opacity=".76"/>']
    put = lines.append
    if not light:
        put('<g class="stars" fill="#e1f5ff">')
        for _ in range(145):
            x, y = rng.randrange(W), rng.randrange(355)
            if (x - 870)**2 + (y-315)**2 > 240**2:
                put(f'<circle cx="{x}" cy="{y}" r="{rng.choice([.8,1,1.4,1.7])}" opacity="{rng.uniform(.35,.94):.2f}"/>')
        put('</g>')
    put('<g fill="none" stroke="#FFE0AD" stroke-width="1.5">')
    for radius, opacity in [(222,.42),(231,.22),(288,.27),(393,.2)]:
        put(f'<circle cx="870" cy="315" r="{radius}" opacity="{opacity}"/>')
    far, near = observatory(light) if treatment == "orbit" else ("", "")
    disc_scale = ' transform="translate(870 315) scale(.81) translate(-870 -315)"' if treatment == "flow" else ""
    put('</g>' + far + '<g class="sun"' + disc_scale + '><circle cx="870" cy="315" r="188" fill="url(#disc)" clip-path="url(#stripes)"/></g>')
    if treatment == "contour":
        put(contour_field(light))
        return "\n".join(lines) + "\n</svg>"
    put(near + '<g class="mist" fill="#FFF0CB">')
    for x, y, span in [(140,185,420),(390,295,360),(1230,245,460),(1010,388,430),(190,392,400),(1050,112,215)]:
        for _ in range(6):
            left = x + rng.randrange(-100, 100)
            put(f'<path d="M{left} {y+rng.randrange(-15,16)}l{rng.randrange(65,span)} -2-100 {rng.randrange(3,8)}Z" opacity=".24"/>')
    put('</g>' + flock(treatment))
    put('<rect y="500" width="1600" height="300" fill="url(#lake)"/>')
    put('<ellipse cx="870" cy="544" rx="275" ry="290" fill="url(#wake)"/>')
    for i in range(2):
        put(f'<g class="water{i}">')
        for _ in range(430):
            v = rng.random()
            y = 500 + 300 * v
            glint = rng.random() < .52
            x = rng.gauss(870, 32 + 96 * v) if glint else rng.randrange(1600)
            length = rng.uniform(3, 60) * (.5 + v)
            tone = rng.choice(["FFF1A5","FF9A43","FFD992"] if glint else ["fff","80C5F8","0B2B48"])
            put(f'<path d="M{x-length/2:.1f} {y:.1f}l{length:.1f} -.4-5 {rng.uniform(1,3+3*v):.1f}Z" '
                f'fill="#{tone}" opacity="{rng.uniform(.32,.94) if glint else rng.uniform(.13,.4):.2f}"/>')
        put('</g>')
    # Two valley walls per layer. The openings widen towards the viewer.
    rng = Random(527)
    silhouettes = [
        [(0,298),(220,211),(460,354),(650,331),(795,439),(850,457),(930,419),(990,443),(1160,330),(1210,367),(1470,220),(1600,283)],
        [(0,242),(176,302),(340,258),(510,379),(565,349),(767,459),(875,490),(1090,423),(1360,288),(1480,306),(1600,180)],
        [(0,200),(185,308),(328,335),(418,318),(661,464),(720,462),(813,508),(935,508),(1030,464),(1110,474),(1405,270),(1600,295)],
        [(0,215),(132,332),(225,345),(286,395),(340,381),(580,492),(740,537),(1010,537),(1180,441),(1240,431),(1490,332),(1600,268)],
        [(0,317),(155,410),(215,415),(383,512),(480,520),(631,585),(1160,585),(1370,491),(1470,458),(1600,383)],
        [(0,447),(86,483),(162,549),(330,577),(385,613),(517,656),(1255,656),(1335,599),(1458,562),(1600,473)]]
    def rough(left, right, amp):
        x,y = left
        a,b = right
        if a - x < 4:
            return [left]
        mid = ((x+a)//2, (y+b)/2 + rng.uniform(-amp,amp))
        return rough(left,mid,amp*.62) + rough(mid,right,amp*.62)
    for k, anchors in enumerate(silhouettes):
        level = [500,501,509,538,586,657][k]
        split = next((i + 1 for i, (_, y) in enumerate(anchors) if y == level - 1), 0)
        for group in ([anchors] if k < 2 else [anchors[:split], anchors[split:]]):
            points = []
            for l,r in zip(group, group[1:], strict=False):
                points.extend(rough(l,r, min((r[0]-l[0])*.09,23)))
            points.append(group[-1])
            coords = " ".join(f"{x},{min(y,level):.1f}" for x,y in points)
            outline = f'M{coords}L{points[-1][0]} {level}H{points[0][0]}Z'
            key = f"cliff{k}-{group[0][0]}"
            put(f'<path id="{key}" d="{outline}" fill="#{peaks[k]}"/>')
            put(f'<clipPath id="clip{key}"><path d="{outline}"/></clipPath>')
            put(f'<g clip-path="url(#clip{key})">')
            for x,y in points[::(4 if k < 4 else 16)]:
                if y > level-6: continue
                dx = (1 if x < 865 else -1) * rng.randint(13,100)
                put(f'<path d="M{x} {y-2:.1f}l{dx} {abs(dx)+rng.randrange(4,50)} -{rng.randrange(5,40)} -23Z" '
                    f'fill="#9FD2FF" opacity="{rng.uniform(.035,.2):.2f}"/>')
            for line in range(1,13 if k < 4 else 5):
                trace = ' '.join(f'{x},{y + line*8 + 6*sin(x*.015+line*.18):.1f}' for x,y in points[::5])
                put(f'<path d="M{trace}" fill="none" stroke="#B5DFFF" stroke-width="1.15" opacity=".15"/>')
            put('</g>')
            if k >= 2:
                put(f'<path d="{outline}" transform="translate(0 {level*1.62:.2f}) scale(1 -.62)" fill="#{peaks[k]}" opacity=".64"/>')
            if k < 4: continue
            for x,y in points[:-1]:
                height = (1 - min(1, min(x, W-x)/550)) * rng.randint(9, 52 if k==4 else 119)
                if height < 4: continue
                put(f'<path transform="translate({x} {min(level,y+4):.1f}) scale({height/100:.3f})" fill="#{peaks[k]}" '
                    'd="M0-100 8-69 4-71 13-47 7-50 17-24 10-26 20 0H-20L-10-27-17-24-7-50-12-46-4-72-8-69Z"/>')
    put('</svg>')
    return '\n'.join(lines)


MOTION = """<style>
@media (prefers-reduced-motion:no-preference) {
.sun { animation: rise 18s ease-in-out infinite }
.birds { animation: glide 18s linear infinite }
.mist { animation: drift 18s ease-in-out infinite }
.water0,.water1 { animation: ripple 6s ease-in-out infinite }
.water1 { animation-delay:-3s }
.stars { animation: glint 9s ease-in-out infinite }
@keyframes rise { 50% { transform:translateY(-20px) } }
@keyframes glide {
  0% { transform:translate(0,0);opacity:1 }
  24% { transform:translate(-125px,-26px);opacity:1 }
  32% { transform:translate(-168px,-31px);opacity:0 }
  33% { transform:translate(352px,-9px);opacity:0 }
  46% { transform:translate(280px,-14px);opacity:1 }
  78% { transform:translate(114px,5px);opacity:1 }
  100% { transform:translate(0,0);opacity:1 }
}
@keyframes drift { 50% { transform:translateX(-58px) } }
@keyframes glint { 50% { opacity:.48 } }
@keyframes ripple { 50% { transform:translateX(14px);opacity:.47 } }
}
</style>"""


def fragment(theme, treatment=None):
    """Share the static geometry with branded compositions, without a second viewport."""
    return landscape(theme == "light", treatment).split("\n", 1)[1].removesuffix("</svg>")


def crop(art, width, height):
    """Fit the height, with the reflection at the center of a clipped placement."""
    scale = height / H
    x = width / 2 - SUN_X * scale
    return f'<g transform="translate({x:g} 0) scale({scale:g})">{art}</g>'


def build():
    from PIL import Image
    import resvg_py
    for theme in ("dark", "light"):
        svg = landscape(theme == "light")
        still = OUT / f"afterglow-{theme}-static.png"
        still.write_bytes(resvg_py.svg_to_bytes(svg_string=svg))
        # The manual displays this smaller copy. Downloads and kits keep the PNG.
        with Image.open(still) as image:
            image.convert("RGB").save(still.with_suffix(".webp"), quality=90, method=6, use_sharp_yuv=True)
        (OUT / f"afterglow-{theme}.svg").write_text(svg.replace("</defs>", "</defs>" + MOTION), encoding="utf-8", newline="\n")
        print(f"[ok] Afterglow · {theme}")


if __name__ == "__main__":
    build()
