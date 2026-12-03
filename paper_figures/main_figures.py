"""Main-text figures 2-5 drawn at print size (6.5 in wide) so that all text stays legible in the manuscript.

Fig. 2 model categories, Fig. 3 internal boxplots (bold panel letters), Fig. 4 temporal grouped bars with truncated
axes (AUPRC from 0.15, AUROC and accuracy from 0.6, six intervals in every panel and a centered legend) and Fig. 5 top
predictors. Fig. 1 is drawn by ``fig1_layouts.py``. Run through ``make_paper_figures.py``.
"""
from common import *
from matplotlib.patches import Rectangle, FancyBboxPatch, Circle
import matplotlib as mpl

mpl.rcParams.update({'font.family': ['Arial', 'Helvetica', 'DejaVu Sans'], 'svg.fonttype': 'none',
                     'axes.linewidth': 0.6, 'xtick.major.width': 0.6, 'ytick.major.width': 0.6})

WIDTH = 6.5  # inches, the text width of the manuscript page
LETTER = 12  # bold panel letter size (pt)
TITLE = 10.5
TICK = 8.5


def panel_label(ax, letter, title, pad=5):
    """Bold lowercase panel letter left of the y-axis labels, level with the top tick, and the metric name above the panel."""
    ax.annotate(letter, xy=(0, 1), xycoords='axes fraction', xytext=(-30, 0), textcoords='offset points',
                fontsize=LETTER, fontweight='bold', ha='center', va='center', annotation_clip=False)
    ax.set_title(title, fontsize=TITLE, pad=pad)


def style_axes(ax, labels, rot=45):
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels, rotation=rot, ha='right', rotation_mode='anchor', fontsize=TICK)
    ax.yaxis.grid(True, ls=':', color='#b6b6b6', lw=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(axis='y', labelsize=TICK)
    for sp in ax.spines.values():
        sp.set_visible(True); sp.set_linewidth(0.6)


def save(fig, stem):
    for ext in ('png', 'svg'):
        fig.savefig(stem + '.' + ext, dpi=300)
    plt.close(fig)


AXES3 = {'AUPRC': (0.15, 0.45), 'AUROC': (0.70, 0.88), 'Accuracy': (0.60, 0.96)}


def fig3(stem=None):
    d = per_repeat(6)
    fig, axs = plt.subplots(1, 3, figsize=(WIDTH, 2.4))
    for k, (ax, met) in enumerate(zip(axs, ['AUPRC', 'AUROC', 'Accuracy'])):
        data = [d[d.model == m][met].values for m in MODELS]
        bp = boxes(ax, data, range(len(MODELS)), [LCOL[m] for m in MODELS], [COL[m] for m in MODELS], width=0.68, lw=0.8)
        for fl in bp['fliers']:
            fl.set_markersize(2.6)
        lo, hi = AXES3[met]
        ax.set_ylim(lo, hi)
        ax.set_yticks(np.round(np.linspace(lo, hi, 7), 2))  # six intervals in every panel
        style_axes(ax, MODELS)
        panel_label(ax, 'abc'[k], met)
    fig.subplots_adjust(left=0.105, right=0.99, top=0.86, bottom=0.27, wspace=0.36)
    save(fig, stem or OUT_F + 'Fig3_internal_boxplots')


def legend_center(fig, y=0.965, size=9.5):
    """Centered one-line legend: dark squares for the 6-year bars and light squares for the 8-year bars."""
    ov = fig.add_axes([0, 0, 1, 1], facecolor='none')
    ov.axis('off'); ov.set_xlim(0, 1); ov.set_ylim(0, 1)
    sq, gap, label_w, between = 0.0125, 0.0215, 0.075, 0.045
    total = 2 * (label_w + 8 * gap) + between
    x = 0.5 - total / 2
    for lab, cd in [('6-year', COL), ('8-year', LCOL)]:
        ov.text(x, y, lab, fontsize=size, va='center', ha='left')
        for i, m in enumerate(MODELS):
            ov.add_patch(Rectangle((x + label_w + i * gap, y - 0.012), sq, 0.024, color=cd[m], lw=0))
        x += label_w + 8 * gap + between


def break_marks(ax):
    """Small double slash on the left axis to flag that the y axis does not start at zero."""
    for dy in (0.012, 0.03):
        ax.plot([-0.045, 0.045], [dy - 0.008, dy + 0.008], transform=ax.transAxes, color='k', lw=0.6, clip_on=False)


AXES4 = {'AUPRC': (0.15, 0.40), 'AUROC': (0.70, 0.85), 'Accuracy': (0.70, 0.90)}


def fig4(stem=None):
    t = pd.read_csv(A + 'temporal_metrics.csv')
    t = t[t.population == 'all']
    fig, axs = plt.subplots(1, 3, figsize=(WIDTH, 2.75))
    for k, (ax, met) in enumerate(zip(axs, ['AUPRC', 'AUROC', 'Accuracy'])):
        for h, cd, off in [(6, COL, -0.19), (8, LCOL, 0.19)]:
            v = [t[(t.horizon == h) & (t.model == m) & (t.metric == met)].estimate.iloc[0] for m in MODELS]
            ax.bar(np.arange(8) + off, v, 0.36, color=[cd[m] for m in MODELS], edgecolor='white', linewidth=0.6)
        lo, hi = AXES4[met]
        ax.set_ylim(lo, hi)
        ax.set_yticks(np.round(np.linspace(lo, hi, 6), 2))  # five intervals in every panel
        ax.set_xlim(-0.6, 7.6)
        style_axes(ax, MODELS)
        panel_label(ax, 'abc'[k], met)
    fig.subplots_adjust(left=0.105, right=0.99, top=0.80, bottom=0.25, wspace=0.36)
    legend_center(fig, y=0.945)
    save(fig, stem or OUT_F + 'Fig4_temporal_grouped_bars')


LABEL = {'ageym': 'Age', 'edstg': 'Education', 'raceeth': 'Race/ethnicity', 'gender': 'Sex', 'mapa': 'Difficulty using\na map',
         'shlt': 'Self-rated health', 'slfmem': 'Self-rated memory', 'doctim': 'Doctor visits\n(previous 2 years)',
         'nrstim': 'Nursing-home stays\n(previous 2 years)', 'nrsnit': 'Nursing-home nights\n(previous 2 years)',
         'livpar': 'Living parents', 'livsib': 'Living siblings', 'weight': 'Weight', 'height': 'Height',
         'drink': 'Ever drinks alcohol', 'proxy': 'Proxy interview', 'adl5a': 'ADL difficulties (0-5)',
         'lbrf': 'Labor force status', 'mstat': 'Marital status', 'stroke': 'Stroke', 'effort': 'CES-D: everything\nan effort',
         'depres': 'CES-D: felt\ndepressed', 'flone': 'CES-D: felt lonely', 'grossa': 'Gross-motor\ndifficulties (0-5)',
         'momage': "Mother's age", 'dadage': "Father's age", 'cendiv': 'Census division'}
FILL = {'ageym': '#ffb4b4', 'edstg': '#d9d0fa', 'raceeth': '#c6e6f3', 'gender': '#e2d2a8', 'mapa': '#fff6ac', 'nrsnit': '#d69a9b',
        'livpar': '#d6e7e9', 'shlt': '#ffdfae', 'doctim': '#efb8e5', 'slfmem': '#d9e6cf', 'weight': '#cde5cd', 'drink': '#d9e6cf',
        'lbrf': '#f5c9a0', 'effort': '#c9d6f0', 'depres': '#e8cfe0', 'proxy': '#cfe8da', 'livsib': '#f3e1c3', 'mstat': '#d8dcb4',
        'stroke': '#e3c5c5', 'adl5a': '#c5d9e8', 'nrstim': '#e4b8b8', 'flone': '#d3c5e8', 'grossa': '#c8e0c0', 'momage': '#e9d8f0',
        'dadage': '#f0e0d0', 'height': '#c8c8c8', 'cendiv': '#e0e0b8'}


def fig5(stem=None):
    p = pd.read_csv(A + 'importance_permutation_h6.csv')
    top = p[p['rank'] <= 5]
    order = ['LR', 'GNB', 'DT', 'LightGBM', 'CatBoost', 'GAT', 'RealMLP', 'TabICL']
    fig, ax = plt.subplots(figsize=(WIDTH, 4.6))
    for r, m in enumerate(order):
        for _, row in top[top.model == m].sort_values('rank').iterrows():
            k = int(row['rank']) - 1
            v = row.variable
            ax.add_patch(plt.Rectangle((k, r), 1, 1, fc=FILL.get(v, '#dddddd'), ec='white', lw=1.6))
            ax.text(k + 0.5, r + 0.5, LABEL.get(v, v), ha='center', va='center', fontsize=8.2, linespacing=1.15)
    ax.set_xlim(0, 5); ax.set_ylim(8, 0)
    ax.set_xticks([i + 0.5 for i in range(5)]); ax.set_xticklabels([f'Rank {i + 1}' for i in range(5)], fontsize=9.5)
    ax.set_yticks([i + 0.5 for i in range(8)]); ax.set_yticklabels(order, fontsize=9.5)
    ax.tick_params(length=0)
    for sp in ax.spines.values():
        sp.set_visible(True); sp.set_linewidth(0.6)
    fig.subplots_adjust(left=0.105, right=0.995, top=0.995, bottom=0.065)
    save(fig, stem or OUT_F + 'Fig5_top5_feature_matrix')


def rbox(ax, x, y, w, h, fc, ec='none', r=2.0, lw=0.8):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f'round,pad=0,rounding_size={r}', fc=fc, ec=ec, lw=lw))


def fig2(stem=None):
    """Four model categories in a 2 x 2 layout at print size."""
    TEAL, ORANGE, GREEN, GREY = '#2aa5c0', '#ffc45c', '#78cba4', '#3a3a3a'
    panels = [('Regression-Based', '#e0f8ce', ['Penalized logistic regression', 'L1 / L2 regularization', 'McCullagh & Nelder (1989), Friedman et al. (2010)']),
              ('Bayesian Probabilistic', '#fbd0d2', ['Gaussian naive Bayes', 'Kononenko (1991), Zhang (2004)', 'Murphy (2012)']),
              ('Tree-Based', '#fff3e2', ['Decision tree: Breiman et al. (2017)', 'LightGBM: Ke et al. (2017)', 'CatBoost: Prokhorenkova et al. (2018)']),
              ('Deep Learning', '#c4effc', ['RealMLP: Holzmüller et al. (2024)', 'TabICL: Qu et al. (2025)', 'GAT: Veličković et al. (2018)'])]
    fig, axs = plt.subplots(2, 2, figsize=(WIDTH, 5.1))
    for k, (ax, (title, bg, lines)) in enumerate(zip(axs.ravel(), panels)):
        ax.set_xlim(0, 100); ax.set_ylim(0, 80); ax.set_aspect('equal'); ax.axis('off')
        rbox(ax, 0, 0, 100, 80, bg, r=5)
        ax.text(50, 73, title, ha='center', va='center', fontsize=12)
        ax.text(50, 12, '\n'.join(lines), ha='center', va='center', fontsize=8.6, linespacing=1.5)
        if k == 0:  # logistic curve with points
            ax.annotate('', xy=(88, 24), xytext=(16, 24), arrowprops=dict(arrowstyle='-', lw=0.9, color=GREY))
            ax.plot([16, 16], [24, 62], color=GREY, lw=0.9)
            xs = np.linspace(16, 88, 100); ys = 28 + 30 / (1 + np.exp(-(xs - 52) / 7))
            ax.plot(xs, ys, color=GREY, lw=1.0)
            for (px, py) in [(34, 50), (24, 38), (47, 41), (36, 30), (68, 55), (78, 60)]:
                ax.add_patch(Circle((px, py), 2.6, fc=GREEN, ec='none'))
        if k == 1:  # bell curve
            ax.annotate('', xy=(88, 24), xytext=(14, 24), arrowprops=dict(arrowstyle='-|>', lw=0.9, color=GREY))
            ax.annotate('', xy=(30, 66), xytext=(30, 22), arrowprops=dict(arrowstyle='-|>', lw=0.9, color=GREY))
            xs = np.linspace(30, 84, 100); ys = 25 + 35 * np.exp(-((xs - 57) ** 2) / (2 * 9 ** 2))
            ax.plot(xs, ys, color=GREY, lw=1.0)
        if k == 2:  # decision tree
            nodes = {'r': (50, 64, TEAL), 'a': (30, 52, TEAL), 'b': (70, 52, TEAL), 'c': (18, 40, ORANGE), 'd': (40, 40, TEAL),
                     'e': (60, 40, ORANGE), 'f': (82, 40, TEAL), 'g': (30, 28, ORANGE), 'h': (50, 28, ORANGE)}
            edges = [('r', 'a'), ('r', 'b'), ('a', 'c'), ('a', 'd'), ('b', 'e'), ('b', 'f'), ('d', 'g'), ('d', 'h')]
            for u, v in edges:
                ax.plot([nodes[u][0], nodes[v][0]], [nodes[u][1], nodes[v][1]], color='#777777', lw=0.8, zorder=1)
            for (x, y, c) in nodes.values():
                ax.add_patch(Circle((x, y), 3.2, fc=c, ec='#777777', lw=0.6, zorder=2))
        if k == 3:  # network
            cols = [(18, [60, 46, 32], GREEN), (40, [62, 48, 34], ORANGE), (62, [57, 39], GREEN), (82, [48], TEAL)]
            for (x0, ys0, _), (x1, ys1, _) in zip(cols[:-1], cols[1:]):
                for y0 in ys0:
                    for y1 in ys1:
                        ax.plot([x0, x1], [y0, y1], color='#666666', lw=0.5, zorder=1)
            for x, yy, c in cols:
                for y in yy:
                    ax.add_patch(Circle((x, y), 3.4, fc=c, ec='#666666', lw=0.5, zorder=2))
    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01, wspace=0.04, hspace=0.04)
    save(fig, stem or OUT_F + 'Fig2_model_categories')


if __name__ == '__main__':
    fig2(); fig3(); fig4(); fig5()
