"""A printable 360-degree dial (A4, 1:1) for the by-eye check V1 of `code_stage4i.py`: writes `dial_v1.pdf` into the current folder.

Run on the host: `python3 scripts/analysis/dial_v1.py`. Print at 100 percent; the 100 mm line checks the scale.
"""
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
MM = 1 / 25.4
fig = plt.figure(figsize=(210 * MM, 297 * MM))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(-105, 105); ax.set_ylim(-148.5, 148.5); ax.set_aspect("equal"); ax.axis("off")
R_OUT = 70
for deg in range(360):
    a = math.radians(90 - deg)  # 0 at the top, numbers grow clockwise
    if deg % 10 == 0: r0, w = R_OUT - 12, 0.6
    elif deg % 5 == 0: r0, w = R_OUT - 8, 0.4
    else: r0, w = R_OUT - 5, 0.2
    ax.plot([r0 * math.cos(a), R_OUT * math.cos(a)], [r0 * math.sin(a), R_OUT * math.sin(a)], color="black", lw=w)
    if deg % 10 == 0:
        ax.text((R_OUT + 6) * math.cos(a), (R_OUT + 6) * math.sin(a), str(deg), ha="center", va="center", fontsize=7, rotation=-deg)
for deg in (0, 90, 120, 170, 180, 190, 270):  # long guide lines through the centre for the angles of the test
    a = math.radians(90 - deg)
    ax.plot([15 * math.cos(a), (R_OUT - 12) * math.cos(a)], [15 * math.sin(a), (R_OUT - 12) * math.sin(a)], color="gray", lw=0.3, ls=":")
for r in (10, 12.5, 15):
    ax.add_patch(plt.Circle((0, 0), r, fill=False, ls="--", lw=0.3))
ax.plot([-3, 3], [0, 0], color="black", lw=0.3); ax.plot([0, 0], [-3, 3], color="black", lw=0.3)
ax.add_patch(plt.Circle((0, 0), R_OUT, fill=False, lw=0.5))
ax.text(0, -100, "Dial for the V1 check: print at 100 % (no 'fit to page'); the outer circle is 140 mm across.\n"
        "Numbers grow clockwise as seen from the shaft end. Cut out a dashed circle to fit around the red disk,\n"
        "or tape the dial behind the motor face, centre on the shaft.", ha="center", va="center", fontsize=8)
ax.plot([-50, 50], [-120, -120], color="black", lw=0.5); ax.text(0, -124, "100 mm (check the print scale)", ha="center", fontsize=7)
fig.savefig("dial_v1.pdf")
