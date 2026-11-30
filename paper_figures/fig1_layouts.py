"""Fig. 1 (study design and predictive modeling workflow) in two layouts, drawn at print size with the original colors.

Three equal panels stacked top to bottom (6.5 in wide, for the portrait manuscript page).

The design follows the original drawing (colored panels with a gray frame and a title band, unfilled gray boxes,
gray arrows, blue people icons, green bars and predictor grid). Only the text size and the spacing were changed.
All counts come from the audited participant flow table, the same source as ``flow_svgs.py``.
"""
import math
from common import *
from matplotlib.patches import FancyBboxPatch, Circle, Wedge, FancyArrow, Rectangle
import matplotlib as mpl

mpl.rcParams.update({'font.family': ['Arial', 'Helvetica', 'DejaVu Sans'], 'svg.fonttype': 'none'})

GRAY, ARROW, TXT = '#9b9b9b', '#a9a9a9', '#1c1c1c'
BG = {'A': '#f8babd', 'B': '#bee6f6', 'C': '#d0e6bf'}
GRID_FILL = [['#138341', '#6db944', '#6db944'], ['#6db944', '#8cc888', '#8cc888'], ['#a8d3a0'] * 3]
BAR_FILL = ['#138341', '#6db944', '#8cc888']
SHORT = {'ageym': 'Age', 'edstg': 'Education', 'raceeth': 'Race/ethnicity', 'mapa': 'Difficulty using\na map',
         'lbrf': 'Labor force\nstatus', 'drink': 'Ever drinks\nalcohol', 'weight': 'Weight', 'effort': 'CES-D: effort',
         'mstat': 'Marital status', 'doctim': 'Doctor visits', 'shlt': 'Self-rated health', 'slfmem': 'Self-rated memory',
         'livpar': 'Living parents', 'nrsnit': 'Nursing-home nights', 'gender': 'Sex'}


def nfmt(x):
    return f'{int(x):,}'


def numbers():
    f = pd.read_csv(A + 'participant_flow.csv')
    flow = {(r['cohort'], int(r['horizon (years)'])): r for _, r in f.iterrows()}
    a6, a8 = int(flow[('2000 baseline', 6)]['analytic cohort']), int(flow[('2000 baseline', 8)]['analytic cohort'])
    t6, t8 = int(flow[('2010 baseline', 6)]['analytic cohort']), int(flow[('2010 baseline', 8)]['analytic cohort'])

    def split(total):  # 60/20/20: test = ceil(0.2 n), validation = ceil(0.25 of the remainder)
        test = math.ceil(0.2 * total)
        val = math.ceil(0.25 * (total - test))
        return total - test - val, val, test
    p = pd.read_csv(A + 'importance_permutation_h6.csv')
    g = p.groupby('variable').agg(rank=('rank', 'mean'), drop=('importance_AUPRC_drop', 'mean'))
    top = list(g.sort_values(['rank', 'drop'], ascending=[True, False]).index[:9])
    return dict(a6=a6, a8=a8, t6=t6, t8=t8, s6=split(a6), s8=split(a8), top=top)


class Panel:
    """Axes in data units: 100 units equal the panel width, so text sizes are the same in every panel."""

    def __init__(self, ax, key, title, h, title_y, div_y, title_fs=13.5, ys=1.0):
        self.ax, self.h, self.key, self.ys = ax, h, key, ys
        H = h * ys
        ax.set_xlim(0, 100); ax.set_ylim(0, H); ax.axis('off')
        ax.add_patch(FancyBboxPatch((0.4, 0.4), 99.2, H - 0.8, boxstyle='round,pad=0,rounding_size=2.4', fc=BG[key], ec=GRAY, lw=2.0))
        ax.plot([0.4, 99.6], [div_y * ys, div_y * ys], color=GRAY, lw=2.0, solid_capstyle='butt')
        ax.text(50, title_y * ys, title, ha='center', va='center', fontsize=title_fs, color=TXT)

    def Y(self, y):
        return y * self.ys

    def text(self, x, y, s, fs=8.5, ha='center', va='center', bold=False, color=TXT, ls=1.2):
        self.ax.text(x, self.Y(y), s, ha=ha, va=va, fontsize=fs, fontweight='bold' if bold else 'normal', color=color, linespacing=ls)

    def rect(self, x0, y0, x1, y1, lw=1.5):
        self.ax.add_patch(Rectangle((x0, self.Y(y0)), x1 - x0, self.Y(y1) - self.Y(y0), fc='none', ec=GRAY, lw=lw))

    def line(self, xs, ys, color=GRAY, lw=1.5):
        self.ax.plot(xs, [self.Y(v) for v in ys], color=color, lw=lw, solid_capstyle='butt', zorder=1)

    def box(self, x0, y0, x1, y1, text, fs=8.5, ls=1.15, lw=1.5):
        self.rect(x0, y0, x1, y1, lw)
        self.text((x0 + x1) / 2, (y0 + y1) / 2, text, fs=fs, ls=ls)

    def table(self, x0, y0, x1, y1, rows, fs=8.0):
        """One box divided into equal rows, each with its own text."""
        self.rect(x0, y0, x1, y1)
        n = len(rows); h = (y1 - y0) / n
        for i, t in enumerate(rows):
            if i:
                self.line([x0, x1], [y1 - i * h, y1 - i * h])
            self.text((x0 + x1) / 2, y1 - (i + 0.5) * h, t, fs=fs)

    def cells(self, x0, y0, x1, y1, rows, fs=7.5):
        """Matrix of cells with thin gray lines; a row of None is drawn as a row of vertical dots."""
        nr, nc = len(rows), 3
        h, w = (y1 - y0) / nr, (x1 - x0) / nc
        self.rect(x0, y0, x1, y1)
        for i in range(1, nr):
            self.line([x0, x1], [y1 - i * h, y1 - i * h])
        for j in range(1, nc):
            self.line([x0 + j * w, x0 + j * w], [y0, y1])
        for i, row in enumerate(rows):
            for j in range(nc):
                t = '⋮' if row is None else row[j]
                self.text(x0 + (j + 0.5) * w, y1 - (i + 0.5) * h, t, fs=fs if row is not None else fs + 1)

    def arrow(self, x0, y0, x1, y1, lw=2.0):
        self.ax.annotate('', xy=(x1, self.Y(y1)), xytext=(x0, self.Y(y0)), arrowprops=dict(arrowstyle='-|>', lw=lw, color=ARROW, shrinkA=0, shrinkB=0, mutation_scale=10))

    def block_arrow(self, x0, x1, y, hw=0.95, hh=2.2, hl=2.6):
        """Gray filled block arrow used between a heading and its sample name."""
        self.ax.add_patch(FancyArrow(x0, self.Y(y), x1 - x0, 0, width=hw, head_width=hh, head_length=hl, length_includes_head=True, fc=ARROW, ec='none'))

    def hollow_arrow(self, x0, x1, y, hw=1.1, hh=2.5, hl=2.6):
        self.ax.add_patch(FancyArrow(x0, self.Y(y), x1 - x0, 0, width=hw, head_width=hh, head_length=hl, length_includes_head=True, fc='none', ec=ARROW, lw=1.6))

    def people(self, cx, cy, s=1.0):
        c = '#28aae2'
        cy = self.Y(cy)
        for dx in (-2.0, 2.0):
            self.ax.add_patch(Circle((cx + dx * s, cy + 2.6 * s), 0.8 * s, fc=c, ec='none'))
            self.ax.add_patch(Wedge((cx + dx * s, cy + 0.9 * s), 1.5 * s, 0, 180, fc=c, ec='none'))
        self.ax.add_patch(Circle((cx, cy + 1.7 * s), 1.05 * s, fc=c, ec='none'))
        self.ax.add_patch(Wedge((cx, cy - 0.5 * s), 2.2 * s, 0, 180, fc=c, ec='white', lw=0.6))

    def bars(self, x0, y0, widths, labels, fs, bh, gap, label_gap=1.4):
        """Horizontal bars (top row first) with an L-shaped axis and ticks, as in the original drawing."""
        n = len(widths)
        top = y0
        bottom = y0 - n * bh - (n - 1) * gap
        for i, (wd, lab, c) in enumerate(zip(widths, labels, BAR_FILL)):
            y = y0 - i * (bh + gap) - bh
            self.text(x0 - label_gap, y + bh / 2, lab, fs=fs, ha='right')
            self.ax.add_patch(Rectangle((x0, self.Y(y)), wd, self.Y(bh), fc=c, ec='#4f6f45', lw=0.7))
        e = 1.2 / self.ys if self.ys > 1 else 1.2
        self.line([x0, x0], [bottom - e, top + e], color=TXT, lw=0.45)
        self.line([x0, x0 + max(widths) + 3], [bottom - e, bottom - e], color=TXT, lw=0.45)
        for k in range(1, 4):
            xx = x0 + k * (max(widths) + 3) / 4
            self.line([xx, xx], [bottom - e, bottom - e - 1.0 / self.ys], color=TXT, lw=0.45)

    def grid3(self, x0, y0, w, h, labels, fs, gap=0.5):
        """3 x 3 predictor grid with L-shaped axes; the most important predictor is the darkest cell."""
        cw, ch = w / 3, h / 3
        for i, lab in enumerate(labels):
            r, c = divmod(i, 3)
            x, y = x0 + c * cw, y0 + h - (r + 1) * ch
            self.ax.add_patch(Rectangle((x + gap / 2, self.Y(y) + gap / 2), cw - gap, self.Y(ch) - gap, fc=GRID_FILL[r][c], ec='white', lw=0.9))
            self.text(x + cw / 2, y + ch / 2, lab, fs=fs, color='white' if i == 0 else TXT, ls=1.05)
        e = 1.0 / self.ys
        self.line([x0 - 1.0, x0 - 1.0], [y0 - e, y0 + h + e], color=TXT, lw=0.45)
        self.line([x0 - 1.0, x0 + w + 1.0], [y0 - e, y0 - e], color=TXT, lw=0.45)


# =========================================================================== layout (panel 100 x 41 units)
def panel_a(P):
    P.text(50, 31.6, 'Dementia-Free (Baseline) & Aged >= 51', fs=9.2)
    P.line([50, 50], [30.2, 26.2])
    P.hollow_arrow(50, 40.0, 26.2); P.hollow_arrow(50, 60.0, 26.2)
    P.box(9, 24.2, 39, 28.2, 'Self-Respondent', fs=9.0); P.box(61, 24.2, 91, 28.2, 'Proxy Respondent', fs=9.0)
    P.text(24, 22.6, 'imrc + dlrc + ser7 + bwc20', fs=8.2); P.text(76, 22.6, 'prmem + iadl5a + prfin', fs=8.2)
    P.box(10, 14.2, 38, 21.0, 'Cognitive Score (0-27)\n<= 6', fs=8.8); P.box(62, 14.2, 90, 21.0, 'Proxy Score (0-11)\n>= 6', fs=8.8)
    P.box(42, 14.2, 58, 21.0, 'Y = 1\n(Dementia\nDeveloped)', fs=7.8, ls=1.05)
    P.arrow(38, 17.6, 42, 17.6); P.arrow(62, 17.6, 58, 17.6)
    P.text(40, 19.6, 'YES', fs=6.6); P.text(60, 19.6, 'YES', fs=6.6)
    P.box(30, 6.4, 70, 10.6, 'Y = 0 (Dementia-Free at Final Wave)', fs=8.4)
    P.line([24, 24], [14.2, 8.5]); P.arrow(24, 8.5, 30, 8.5)
    P.line([76, 76], [14.2, 8.5]); P.arrow(76, 8.5, 70, 8.5)
    P.text(21.4, 11.4, 'NO', fs=7.4); P.text(78.6, 11.4, 'NO', fs=7.4)
    P.text(50, 2.7, 'Died by the final wave, lost to follow-up, or outcome not available: excluded from the analysis', fs=8.4)


def panel_b(P, d):
    P.text(49.5, 31.2, f'Final Analytic Sample (n = {nfmt(d["a6"])} / {nfmt(d["a8"])})', fs=9.2)
    P.arrow(49.5, 29.6, 49.5, 25.4)
    P.text(4, 27.6, 'Stratified Sampling', fs=9.0, ha='left')
    for i, (name, k) in enumerate([('Training', 0), ('Validation', 1), ('Test', 2)]):
        cy = 21.6 - i * 6.2
        P.people(7.6, cy - 0.5, 1.0)
        P.text(13.0, cy + 1.2, name, fs=9.0, ha='left')
        P.text(13.0, cy - 1.7, f'(n = {nfmt(d["s6"][k])} / {nfmt(d["s8"][k])})', fs=8.0, ha='left')
    P.table(35, 9.6, 64, 25.4, ['6-Year Prediction', '2000 (Features) + 2006 (Labels)', '8-Year Prediction', '2000 (Features) + 2008 (Labels)'], fs=8.0)
    P.text(82, 28.0, 'Training:Validation:Test = 6:2:2', fs=8.2)
    P.cells(67, 9.6, 97, 25.4, [('Training 1', 'Validation 1', 'Test 1'), ('Training 2', 'Validation 2', 'Test 2'), None, ('Training10', 'Validation10', 'Test10')], fs=7.4)
    P.text(50, 3.4, '10 repeated stratified splits: tuned by validation AUPRC and F1; refitted on training + validation, tested once', fs=8.2)


def panel_c(P, d):
    P.text(3, 32.9, 'Training', fs=9.2, ha='left'); P.block_arrow(14.2, 20.0, 32.9); P.text(21.0, 32.9, 'HRS 2000 Analytic Sample', fs=9.2, ha='left')
    P.table(3, 25.4, 49.0, 30.8, [f'6-Year Prediction (n = {nfmt(d["a6"])})', '2000(Features)+2006(Labels)'], fs=8.6)
    P.table(3, 19.2, 49.0, 24.6, [f'8-Year Prediction (n = {nfmt(d["a8"])})', '2000(Features)+2008(Labels)'], fs=8.6)
    P.text(3, 16.5, 'Test', fs=9.2, ha='left'); P.block_arrow(14.2, 20.0, 16.5); P.text(21.0, 16.5, 'HRS 2010 Analytic Sample', fs=9.2, ha='left')
    P.table(3, 9.0, 49.0, 14.4, [f'6-Year Prediction (n = {nfmt(d["t6"])})', '2010(Features)+2016(Labels)'], fs=8.6)
    P.table(3, 2.8, 49.0, 8.2, [f'8-Year Prediction (n = {nfmt(d["t8"])})', '2010(Features)+2018(Labels)'], fs=8.6)
    P.bars(63.0, 33.6, [32, 25.3, 18.7], ['AUPRC', 'AUROC', 'Accuracy'], 8.2, 2.5, 1.2)
    P.text(80.5, 20.6, 'Model Performance', fs=8.6)
    P.grid3(64.0, 4.4, 33.0, 12.4, [SHORT.get(v, v) for v in d['top']], 6.2)
    P.text(80.5, 2.0, 'Feature Importance', fs=8.6)


def draw(stem):
    """Three equal panels stacked top to bottom (6.5 in wide, for the portrait manuscript page)."""
    d = numbers()
    specs = [('A', 'Outcome Labeling', panel_a), ('B', 'Internal Validation', panel_b), ('C', 'Temporal Validation', panel_c)]
    w, ph, tt, dv, tfs = 6.5, 41, 38.2, 35.4, 13.0
    pw_in = 6.42
    ph_in = pw_in * ph / 100
    gap_in = 0.09
    h_in = 3 * ph_in + 2 * gap_in + 0.04
    fig = plt.figure(figsize=(w, h_in))
    for i, (key, title, fn) in enumerate(specs):
        top = h_in - 0.02 - i * (ph_in + gap_in)
        ax = fig.add_axes([(w - pw_in) / 2 / w, (top - ph_in) / h_in, pw_in / w, ph_in / h_in])
        P = Panel(ax, key, title, ph, tt, dv, tfs)
        fn(P) if key == 'A' else fn(P, d)
    for ext in ('png', 'svg'):
        fig.savefig(stem + '.' + ext, dpi=300)
    plt.close(fig)


def main():
    draw(OUT_F + 'Fig1_workflow')


if __name__ == '__main__':
    main()
