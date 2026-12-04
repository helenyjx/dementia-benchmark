"""Supplementary Fig. S1 (participant flow).

The drawing is the editable SVG template ``S1_template.svg``. This script replaces every count in it with the audited
values from ``participant_flow.csv`` and rasterizes it to PNG with a headless Chromium-based browser (``--chrome`` or
the CHROME environment variable). The intermediate SVG is not kept.
"""
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from common import *

TEMPLATE = Path(__file__).parent / 'S1_template.svg'


def n(x):
    return f'{int(x):,}'


def flow_table():
    f = pd.read_csv(A + 'participant_flow.csv')
    return {(r['cohort'], int(r['horizon (years)'])): r for _, r in f.iterrows()}


def seq(svg, pattern, values, flags=0):
    it = iter(values)
    return re.sub(pattern, lambda m: next(it), svg, flags=flags)


def s1():
    flow = flow_table()
    svg = TEMPLATE.read_text(encoding='utf-8')
    order = [('2000 baseline', 6), ('2000 baseline', 8), ('2010 baseline', 6), ('2010 baseline', 8)]
    base = [('2000 baseline', 6), ('2010 baseline', 6)]
    svg = seq(svg, r'interviewed, n = [\d,]+', [f'interviewed, n = {n(flow[k]["interviewed at baseline"])}' for k in base])
    svg = seq(svg, r'Aged 50 or younger: [\d,]+ \| Dementia at baseline: [\d,]+',
              [f'Aged 50 or younger: {n(flow[k]["excluded: age <= 50"])} | Dementia at baseline: {n(flow[k]["excluded: dementia at baseline"])}' for k in base])
    svg = seq(svg, r'Baseline dementia status unknown: [\d,]+', [f'Baseline dementia status unknown: {n(flow[k]["excluded: baseline dementia status unknown"])}' for k in base])
    svg = seq(svg, r'>n = [\d,]+<', [f'>n = {n(flow[k]["eligible"])}<' for k in base])
    svg = seq(svg, r'regardless of dementia: [\d,]+', [f'regardless of dementia: {n(flow[k]["excluded: died by final wave"])}' for k in order])
    # The label has two lines ("Loss to follow-up or" / "outcome not available: N"); only the count changes.
    svg = seq(svg, r'outcome not available: [\d,]+',
              [f'outcome not available: {n(int(flow[k]["excluded: loss to follow-up"]) + int(flow[k]["excluded: outcome not available after final interview"]))}' for k in order])
    svg = seq(svg, r'n = [\d,]+ \| Incident dementia: [\d,]+',
              [f'n = {n(flow[k]["analytic cohort"])} | Incident dementia: {n(flow[k]["incident dementia"])}' for k in order])
    return svg, (1704.4, 709.6, 2.5)


def find_chrome(explicit=None):
    for c in [explicit, os.environ.get('CHROME'), '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
              shutil.which('google-chrome'), shutil.which('chromium'), shutil.which('chromium-browser')]:
        if c and Path(c).exists():
            return c
    return None


def rasterize(svg_path, png_path, width, height, scale, chrome):
    tmp = Path(tempfile.mkdtemp()) / 'page.html'
    tmp.write_text(f'<html><body style="margin:0;background:#fff"><img src="file://{svg_path}" width="{width}" '
                   f'height="{height}" style="display:block"></body></html>', encoding='utf-8')
    subprocess.run([chrome, '--headless=new', '--disable-gpu', '--hide-scrollbars', f'--force-device-scale-factor={scale}',
                    f'--window-size={int(round(width))},{int(round(height))}', f'--screenshot={png_path}', f'file://{tmp}'],
                   check=True, capture_output=True)


def rasterize_scaled(svg_text, png_path, width, height, scale, chrome, font_scale):
    """Rasterize an SVG after scaling every <text> about its own centre. Returns the SVG with the scaling applied."""
    body = svg_text.split('?>', 1)[1] if svg_text.lstrip().startswith('<?xml') else svg_text
    body = body.replace('<svg ', f'<svg width="{width}" height="{height}" style="display:block" ', 1)
    script = ("<script>const K=%s;document.querySelectorAll('svg text').forEach(t=>{const b=t.getBBox();if(!b.width)return;"
              "const cx=b.x+b.width/2,cy=b.y+b.height/2;t.setAttribute('transform',(t.getAttribute('transform')||'')"
              "+' translate('+cx+' '+cy+') scale('+K+') translate('+(-cx)+' '+(-cy)+')');});</script>" % font_scale)
    tmp = Path(tempfile.mkdtemp()) / 'page.html'
    tmp.write_text(f'<html><body style="margin:0;background:#fff">{body}{script}</body></html>', encoding='utf-8')
    common_args = [chrome, '--headless=new', '--disable-gpu', '--virtual-time-budget=3000']
    subprocess.run(common_args + ['--hide-scrollbars', f'--force-device-scale-factor={scale}',
                                  f'--window-size={int(round(width))},{int(round(height))}', f'--screenshot={png_path}', f'file://{tmp}'],
                   check=True, capture_output=True)
    dom = subprocess.run(common_args + ['--dump-dom', f'file://{tmp}'], check=True, capture_output=True, text=True).stdout
    found = re.search(r'<svg\b.*</svg>', dom, flags=re.S)
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + found.group(0).replace(f' width="{width}" height="{height}" style="display:block"', '', 1)


def main(which=('s1',), chrome=None, font_scale=1.0):
    chrome = find_chrome(chrome)
    png = (Path(OUT_S) / 'S1_sample_flow.png').resolve()
    svg, (w, h, sc) = s1()
    if not chrome:
        print('s1: no Chromium/Chrome found for the PNG (set --chrome or CHROME)')
    elif font_scale != 1:
        rasterize_scaled(svg, png, w, h, sc, chrome, font_scale)
    else:
        with tempfile.TemporaryDirectory() as tmp:
            svg_path = Path(tmp) / 'S1.svg'
            svg_path.write_text(svg, encoding='utf-8')
            rasterize(svg_path.resolve(), png, w, h, sc, chrome)


if __name__ == '__main__':
    main()
