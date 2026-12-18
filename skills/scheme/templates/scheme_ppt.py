"""Turn the matplotlib scheme figures into editable PowerPoint slides.

  conda run -n base python scripts/scheme_ppt.py export     # run the scheme scripts, write figures/ppt_elements/<name>/
  conda run -n base python scripts/scheme_ppt.py build <out.pptx>

export: Figure.savefig is wrapped, so the scheme scripts run unchanged. Every finished figure is walked:
  boxes, circles, polygons      -> PowerPoint shapes
  arrows and short thick lines  -> connectors and open freeforms
  text                          -> text boxes (Arial, subscripts kept)
  plain images (renders)        -> pictures
  the rest (thin network links, small nodes, curves, clipped gradients, scatter) -> transparent raster pieces
build: one slide per figure, figure inches mapped to the slide with one scale (report-to-ppt rule).
"""
import json
import runpy
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import numpy as np  # noqa: E402
from matplotlib import colors as mc  # noqa: E402
from matplotlib import patches as mp  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402
from matplotlib.image import AxesImage  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from PIL import Image  # noqa: E402

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "figures" / "ppt_elements"
SCRIPTS = ["make_schemes.py", "make_main_scheme.py", "make_model_scheme.py", "make_workflow_scheme.py"]
ORDER = ["scheme_main", "scheme_1_single_donor", "scheme_2_pocket", "scheme_3_cu", "scheme_4_reaction", "scheme_pathway",
         "scheme_electronic", "scheme_workflow", "scheme_multimodal"]
_savefig = Figure.savefig
SYMBOL = {"\\times": "×", "\\geq": "≥", "\\leq": "≤", "\\to": "→", "\\cdot": "*"}


def col(c):
    r, g, b, a = mc.to_rgba(c)
    return "%02X%02X%02X" % (round(r * 255), round(g * 255), round(b * 255)), round(float(a), 3)


def math_runs(m, italic=False):
    out, buf, i = [], "", 0

    def flush():
        nonlocal buf
        if buf:
            out.append([buf, 0, italic])
            buf = ""

    while i < len(m):
        if m.startswith("\\mathit{", i) or m.startswith("\\mathrm{", i):
            flush()
            depth, j = 1, i + 8
            while depth:
                depth += {"{": 1, "}": -1}.get(m[j], 0)
                j += 1
            out += math_runs(m[i + 8:j - 1], m[i + 5:i + 7] == "it")
            i = j
        elif m[i] in "_^":
            flush()
            base = -25000 if m[i] == "_" else 30000
            if m[i + 1] == "{":
                j = m.index("}", i + 2)
                body, i = m[i + 2:j], j + 1
            else:
                body, i = m[i + 1], i + 2
            out.append([body.replace("\\ ", " "), base, italic])
        elif m.startswith("\\ ", i):
            buf += " "
            i += 2
        elif m[i] == "\\" and any(m.startswith(k, i) for k in SYMBOL):
            k = next(k for k in SYMBOL if m.startswith(k, i))
            buf += SYMBOL[k]
            i += len(k)
        else:
            buf += m[i]
            i += 1
    flush()
    return out


def runs_of(s):
    out = []
    for k, part in enumerate(s.split("$")):
        if k % 2 == 0:
            if part:
                out.append([part, 0, False])
        else:
            out += math_runs(part)
    return out


def export(fig, name):
    fig.canvas.draw()
    rend = fig.canvas.get_renderer()
    dpi = fig.dpi
    W, H = (float(v) for v in fig.get_size_inches())
    d = OUT / name
    d.mkdir(parents=True, exist_ok=True)
    els, handled, rest = [], [], []

    def P(xy):                                   # display px -> inches from the top left
        return [round(float(xy[0]) / dpi, 4), round(H - float(xy[1]) / dpi, 4)]

    def box_of(bb):
        return [round(bb.x0 / dpi, 4), round(H - bb.y1 / dpi, 4), round(bb.width / dpi, 4), round(bb.height / dpi, 4)]

    for ax in fig.axes:
        for p in ax.patches:
            if not p.get_visible():
                continue
            (fc, fa), (ec, ea), lw, z = col(p.get_facecolor()), col(p.get_edgecolor()), float(p.get_linewidth()), p.get_zorder()
            style = dict(fc=fc, fa=fa, ec=ec, ea=ea if lw > 0 else 0, lw=lw, z=z)
            cp = p.get_clip_path()
            if cp is not None and getattr(cp, "_patch", None) is not ax.patch:
                rest.append(p)
            elif isinstance(p, mp.FancyArrowPatch):
                a, b = p.get_transform().transform(np.array(p._posA_posB, dtype=float))
                c, ca = (ec, ea) if ea > 0 else (fc, fa)
                els.append(dict(kind="arrow", p=[P(a), P(b)], ec=c, ea=ca, lw=lw, z=z))
                handled.append(p)
            elif isinstance(p, mp.FancyBboxPatch):
                bs = p.get_boxstyle()
                pad = float(getattr(bs, "pad", 0) or 0)
                rnd = getattr(bs, "rounding_size", None)
                rnd = (pad if rnd is None else float(rnd)) if type(bs).__name__.startswith("Round") else 0.0
                x, y, w, h = p.get_x() - pad, p.get_y() - pad, p.get_width() + 2 * pad, p.get_height() + 2 * pad
                q = p.get_transform().transform([[x, y], [x + w, y + h], [x + rnd, y]])
                (x0, y1), (x1, y0) = P(q[0]), P(q[1])
                els.append(dict(kind="round" if rnd else "rect", box=[x0, y0, x1 - x0, y1 - y0], r=round(abs(q[2][0] - q[0][0]) / dpi, 4), **style))
                handled.append(p)
            elif isinstance(p, mp.Ellipse):       # Circle is an Ellipse
                if p.get_window_extent(rend).width / dpi <= 0.34:
                    rest.append(p)                # small dots (network nodes, markers) stay in the raster
                else:
                    els.append(dict(kind="oval", box=box_of(p.get_window_extent(rend)), **style))
                    handled.append(p)
            elif isinstance(p, mp.Rectangle):
                els.append(dict(kind="rect", box=box_of(p.get_window_extent(rend)), r=0, **style))
                handled.append(p)
            else:
                polys = p.get_path().transformed(p.get_transform()).to_polygons(closed_only=False)
                if not polys or max(len(q) for q in polys) > 60:
                    rest.append(p)
                else:
                    for q in polys:
                        els.append(dict(kind="poly", p=[P(v) for v in q], closed=True, **style))
                    handled.append(p)
        for ln in ax.lines:
            if not ln.get_visible():
                continue
            xy = ln.get_transform().transform(np.nan_to_num(ln.get_xydata(), nan=0.0))
            bad = np.isnan(ln.get_xydata()).any(axis=1)
            segs, cur = [], []
            for v, b in zip(xy, bad):
                if b:
                    if len(cur) > 1:
                        segs.append(cur)
                    cur = []
                else:
                    cur.append(P(v))
            if len(cur) > 1:
                segs.append(cur)
            simple = ln.get_linewidth() >= 1.15 and ln.get_marker() in (None, "None", "", " ") and segs and max(len(s) for s in segs) <= 8
            cp = ln.get_clip_path()
            if not simple or (cp is not None and getattr(cp, "_patch", None) is not ax.patch):
                rest.append(ln)
                continue
            c, ca = col(ln.get_color())
            a = ln.get_alpha()
            for s in segs:
                els.append(dict(kind="poly", p=s, closed=False, fc=c, fa=0, ec=c, ea=ca if a is None else float(a), lw=float(ln.get_linewidth()),
                                dash=ln.get_linestyle() not in ("-", "solid"), z=ln.get_zorder()))
            handled.append(ln)
        k_img = 0
        for im in ax.images:
            if not im.get_visible():
                continue
            cp = im.get_clip_path()
            if not isinstance(im, AxesImage) or (cp is not None and getattr(cp, "_patch", None) is not ax.patch):
                rest.append(im)
                continue
            arr = im.get_array()
            rgba = im.to_rgba(arr, bytes=True) if arr.ndim == 2 else np.asarray(Image.fromarray(
                (np.clip(arr, 0, 1) * 255).astype("uint8") if arr.dtype.kind == "f" else np.asarray(arr)).convert("RGBA"))
            if im.origin == "lower":
                rgba = rgba[::-1]
            x0, x1, y0, y1 = im.get_extent()
            q = ax.transData.transform([[min(x0, x1), max(y0, y1)], [max(x0, x1), min(y0, y1)]])
            (ax0, ay0), (ax1, ay1) = P(q[0]), P(q[1])
            ax0, ax1 = min(ax0, ax1), max(ax0, ax1)     # an inverted axis (imshow heat map) gives a negative size
            ay0, ay1 = min(ay0, ay1), max(ay0, ay1)
            big = Image.fromarray(np.ascontiguousarray(rgba))
            if min(big.size) < 200:                # tiny arrays (colour bars, maps): upsample so PowerPoint shows them smooth
                f = int(np.ceil(400 / max(1, min(big.size))))
                # a one-pixel-wide strip is a gradient (smooth); a small 2-D array is a heat map (keep the cells sharp)
                big = big.resize((min(big.size[0] * f, 2400), min(big.size[1] * f, 2400)),
                                 Image.BILINEAR if min(big.size) == 1 else Image.NEAREST)
            fn = f"image_{fig.axes.index(ax)}_{k_img}.png"   # one name per axes; a bare counter collides between axes
            big.save(d / fn)
            k_img += 1
            els.append(dict(kind="image", file=fn, box=[ax0, ay0, ax1 - ax0, ay1 - ay0], z=im.get_zorder()))
            handled.append(im)
        rest += [c for c in ax.collections if c.get_visible()]
        for t in ax.texts:
            if not t.get_visible() or not t.get_text().strip():
                continue
            bb = t.get_window_extent(rend)
            c, ca = col(t.get_color())
            bp = t.get_bbox_patch()
            els.append(dict(kind="text", lines=[runs_of(s) for s in t.get_text().split("\n")], box=box_of(bb), size=float(t.get_fontsize()),
                            color=c, ha=t.get_ha(), rot=float(t.get_rotation()), bold=str(t.get_fontweight()) in ("bold", "700"),
                            bg=col(bp.get_facecolor())[0] if bp is not None and col(bp.get_facecolor())[1] > 0 else None, z=t.get_zorder()))
            handled.append(t)

    # raster pieces: everything that was not exported, in two layers (below and above the shapes)
    from scipy import ndimage
    RD = 300
    for layer, keep in (("low", lambda a: a.get_zorder() < 1), ("high", lambda a: a.get_zorder() >= 1)):
        show = [a for a in rest if keep(a)]
        if not show:
            continue
        hidden = handled + [a for a in rest if not keep(a)]
        for a in hidden:
            a.set_visible(False)
        tmp = d / f"_layer_{layer}.png"
        _savefig(fig, tmp, dpi=RD, transparent=True)
        for a in hidden:
            a.set_visible(True)
        img = Image.open(tmp).convert("RGBA")
        mask = np.asarray(img)[..., 3] > 8
        for grow in (0.12, 0.4, 1.0):
            lab, n = ndimage.label(ndimage.binary_dilation(mask, iterations=max(1, int(RD * grow / 2))))
            if n <= 30:
                break
        for k, sl in enumerate(ndimage.find_objects(lab)):
            ys, xs = np.where(mask[sl])
            if len(ys) == 0:
                continue
            y0, y1, x0, x1 = sl[0].start + ys.min(), sl[0].start + ys.max() + 1, sl[1].start + xs.min(), sl[1].start + xs.max() + 1
            fn = f"raster_{layer}_{k}.png"
            img.crop((x0, y0, x1, y1)).save(d / fn)
            els.append(dict(kind="image", file=fn, box=[round(x0 / RD, 4), round(y0 / RD, 4), round((x1 - x0) / RD, 4), round((y1 - y0) / RD, 4)],
                            z=0.5 if layer == "low" else 50, raster=True))
        tmp.rename(d / f"layer_{layer}_full.png")
    (d / "elements.json").write_text(json.dumps(dict(name=name, fig_w_in=W, fig_h_in=H, elements=els), ensure_ascii=False))
    kinds = {}
    for e in els:
        kinds[e["kind"]] = kinds.get(e["kind"], 0) + 1
    print("exported", name, kinds)


def _patched(self, fname, *args, **kwargs):
    if str(fname).endswith(".png") and "ppt_elements" not in str(fname):
        try:
            export(self, Path(str(fname)).stem)
        except Exception as err:  # the figure itself must still be written
            print("EXPORT FAILED", fname, repr(err))
    return _savefig(self, fname, *args, **kwargs)


def run_export():
    Figure.savefig = _patched
    sys.path.insert(0, str(BASE / "scripts"))
    for s in SCRIPTS:
        runpy.run_path(str(BASE / "scripts" / s), run_name="__main__")


def build(out):
    """Plain deck: one blank slide per figure, mapped with the report-to-ppt scale."""
    from pptx import Presentation
    from pptx.util import Emu
    prs = Presentation()
    prs.slide_width, prs.slide_height = Emu(int(13.333 * 914400)), Emu(int(7.5 * 914400))
    place = make_place()
    for name in ORDER:
        place(prs.slides.add_slide(prs.slide_layouts[6]), name, 0.4, 0.3, 13.333 - 0.8, 7.5 - 0.6, centre=False)
    prs.save(out)
    print("saved", out)


def make_place():
    """Return place(slide, name, x, y, w, h): put the editable pieces of one figure into a box on a slide (inches)."""
    from lxml import etree
    from pptx.dml.color import RGBColor
    from pptx.enum.dml import MSO_LINE
    from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
    from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
    from pptx.oxml.ns import qn
    from pptx.util import Emu, Pt  # noqa: F811

    IN = 914400

    def alpha(fill_parent, a):
        if a < 1:
            clr = fill_parent.find(qn("a:solidFill"))[0]
            etree.SubElement(clr, qn("a:alpha")).set("val", str(int(a * 100000)))

    def paint(sh, e, sc):
        if e.get("fa", 0) > 0:
            sh.fill.solid()
            sh.fill.fore_color.rgb = RGBColor.from_string(e["fc"])
            alpha(sh.fill._xPr, e["fa"])
        else:
            sh.fill.background()
        if e.get("ea", 0) > 0 and e.get("lw", 0) > 0:
            sh.line.color.rgb = RGBColor.from_string(e["ec"])
            sh.line.width = Pt(max(0.25, e["lw"] * sc))
            alpha(sh.line._get_or_add_ln(), e["ea"])
            if e.get("dash"):
                sh.line.dash_style = MSO_LINE.DASH
        else:
            sh.line.fill.background()
        st = sh._element.find(qn("p:style"))
        if st is not None:
            sh._element.remove(st)                # no theme shadow or theme colours

    def place(slide, name, bx, by, bw, bh, centre=True):
        data = json.loads((OUT / name / "elements.json").read_text())
        W, H = data["fig_w_in"], data["fig_h_in"]
        sc = min(bh / H, bw / W)
        ox, oy = (bx + (bw - W * sc) / 2, by + (bh - H * sc) / 2) if centre else (bx, by)
        X = lambda v: Emu(int((ox + v * sc) * IN))       # noqa: E731
        Y = lambda v: Emu(int((oy + v * sc) * IN))       # noqa: E731
        L = lambda v: Emu(max(1, int(v * sc * IN)))      # noqa: E731
        count = {}
        order = sorted(enumerate(data["elements"]), key=lambda t: (t[1]["kind"] == "text", t[1]["z"], t[0]))
        for _, e in order:
            k = e["kind"]
            count[k] = count.get(k, 0) + 1
            tag = f"{'raster' if e.get('raster') else k}_{count[k]}"
            if k in ("round", "rect", "oval"):
                x, y, w, h = e["box"]
                kind = {"round": MSO_SHAPE.ROUNDED_RECTANGLE, "rect": MSO_SHAPE.RECTANGLE, "oval": MSO_SHAPE.OVAL}[k]
                sh = slide.shapes.add_shape(kind, X(x), Y(y), L(w), L(h))
                if k == "round":
                    sh.adjustments[0] = min(0.5, e["r"] / max(1e-6, min(w, h)))
                paint(sh, e, sc)
            elif k == "poly":
                pts = [(int(X(px)), int(Y(py))) for px, py in e["p"]]
                fb = slide.shapes.build_freeform(pts[0][0], pts[0][1], scale=1.0)
                fb.add_line_segments(pts[1:], close=e["closed"])
                sh = fb.convert_to_shape()
                paint(sh, e, sc)
            elif k == "arrow":
                (x0, y0), (x1, y1) = e["p"]
                sh = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, X(x0), Y(y0), X(x1), Y(y1))
                sh.line.color.rgb = RGBColor.from_string(e["ec"])
                sh.line.width = Pt(max(0.5, e["lw"] * sc))
                etree.SubElement(sh.line._get_or_add_ln(), qn("a:tailEnd")).attrib.update({"type": "triangle", "w": "med", "len": "med"})
                st = sh._element.find(qn("p:style"))
                if st is not None:
                    sh._element.remove(st)
            elif k == "image":
                x, y, w, h = e["box"]
                sh = slide.shapes.add_picture(str(OUT / name / e["file"]), X(x), Y(y), L(w), L(h))
            else:
                x, y, w, h = e["box"]
                rot = e["rot"] % 360
                cx, cy = x + w / 2, y + h / 2
                if abs(rot - 90) < 1 or abs(rot - 270) < 1:
                    w, h = h, w
                grow = 0.25 * w + 0.1
                if e["ha"] == "left":
                    x0, w0 = cx - w / 2, w + grow
                elif e["ha"] == "right":
                    x0, w0 = cx - w / 2 - grow, w + grow
                else:
                    x0, w0 = cx - w / 2 - grow / 2, w + grow
                sh = slide.shapes.add_textbox(X(x0), Y(cy - h / 2), L(w0), L(h))
                if abs(rot - 90) < 1 or abs(rot - 270) < 1:
                    sh.rotation = -rot
                tf = sh.text_frame
                tf.word_wrap = False
                tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
                tf.vertical_anchor = MSO_ANCHOR.MIDDLE
                for i, runs in enumerate(e["lines"]):
                    para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
                    para.alignment = {"left": PP_ALIGN.LEFT, "right": PP_ALIGN.RIGHT}.get(e["ha"], PP_ALIGN.CENTER)
                    para.line_spacing = 0.85
                    for text, base, italic in runs:
                        r = para.add_run()
                        r.text = text
                        r.font.name, r.font.size, r.font.italic, r.font.bold = "Arial", Pt(round(e["size"] * sc, 1)), italic, e["bold"]
                        r.font.color.rgb = RGBColor.from_string(e["color"])
                        if base:
                            r._r.get_or_add_rPr().set("baseline", str(base))
                if e.get("bg"):
                    sh.fill.solid()
                    sh.fill.fore_color.rgb = RGBColor.from_string(e["bg"])
            sh.name = tag
        print(name, count)

    return place


if __name__ == "__main__":
    if sys.argv[1] == "export":
        run_export()
    else:
        build(sys.argv[2])
