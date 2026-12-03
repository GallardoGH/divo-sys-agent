from divosys import faces

px = faces.FACES["idle"][0][0]
rects = []
for y in range(16):
    x = 0
    while x < 16:
        r, g, b = px[y * 16 + x]
        if (r, g, b) != (0, 0, 0):
            x2 = x
            while x2 + 1 < 16 and px[y * 16 + x2 + 1] == (r, g, b):
                x2 += 1
            rects.append(f'<rect x="{x}" y="{y}" width="{x2 - x + 1}" height="1" fill="rgb({r},{g},{b})"/>')
            x = x2 + 1
        else:
            x += 1
svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16">'
       '<rect width="16" height="16" rx="3" fill="rgb(29,25,22)"/>' + "".join(rects) + "</svg>")
open("divosys/web/icon.svg", "w", encoding="utf-8").write(svg)
print("svg bytes:", len(svg), "rects:", len(rects))
