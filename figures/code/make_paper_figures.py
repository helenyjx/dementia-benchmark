"""Rebuild the manuscript figures (Fig. 1-5 and Supplementary Fig. S1-S9) from the saved results.

    python figures/code/make_paper_figures.py --result /path/to/result --output outputs/paper_figures

``--result`` is the result package (or the ``artifacts/`` tree of a full run) containing ``tables/audited_sources``,
``predictions/final/h{6,8}/<model>/metrics.csv`` and ``imputation_comparison/final/h6/<model>/*.csv``.
Figures whose inputs are missing are skipped with a message. Fig. 1-5 are drawn at print size (6.5 in wide, text 7-12 pt)
by ``fig1_layouts.py`` (vertical and horizontal Fig. 1) and ``main_figures.py``.
Supplementary Fig. S5 is drawn from ``S5_template.svg`` and rasterized with a headless Chrome/Chromium (``--chrome``).
All figures are written as PNG.
"""
import argparse
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STAGES = ['fig1', 'fig2', 'fig3', 'fig4', 'fig5', 's1', 's2', 's3', 's4', 's5', 's6', 's7', 's8', 's9']
# Text of the supplementary figures is enlarged by these factors (layout, line widths and data are unchanged).
SUPP_FONT_SCALE = {'s1': 1.3, 's2': 1.3, 's3': 1.1, 's4': 1.3, 's5': 1.12, 's6': 1.3, 's7': 1.3, 's8': 1.25, 's9': 1.2}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--result', type=Path, required=True)
    ap.add_argument('--output', type=Path, default=Path('outputs/paper_figures'))
    ap.add_argument('--only', default=','.join(STAGES), help='comma-separated subset of: ' + ','.join(STAGES))
    ap.add_argument('--chrome', help='Chrome/Chromium executable used to rasterize Supplementary Fig. S5')
    args = ap.parse_args()
    os.environ['HRS_RESULT'] = str(args.result.resolve())
    os.environ['HRS_FIGURE_OUT'] = str(args.output.resolve())
    sys.path.insert(0, str(HERE))
    import common
    import font_scale  # noqa: F401  (scales text when a figure is saved, see FONT_SCALE)
    import fig_box_bar, fig_supp, flow_svgs, main_figures, fig1_layouts
    jobs = {
        'fig1': fig1_layouts.main,
        'fig2': main_figures.fig2,
        'fig3': main_figures.fig3,
        'fig4': main_figures.fig4,
        'fig5': main_figures.fig5,
        's5': lambda: flow_svgs.main(('s5',), args.chrome, font_scale=SUPP_FONT_SCALE['s5']),
        's1': lambda: fig_box_bar.box_fig(['Precision', 'Recall', 'F1'], ['Precision', 'Recall', 'F1 Score'], common.OUT_S + 'S1_internal_boxplots', prefix=False,
                                          lims={'Precision': (0.0, 0.80, 8, 2, 0.5), 'Recall': (0.0, 0.96, 8, 2, 0.5), 'F1': (0.0, 0.48, 8, 2, 0.5)}),  # eight intervals in every panel, small space below zero
        's2': lambda: fig_box_bar.bar_fig(['Precision', 'Recall', 'F1'], ['Precision', 'Recall', 'F1 Score'], common.OUT_S + 'S2_temporal_grouped_bars', prefix=False,
                                          lims={'Precision': (0.12, 0.36, 6, 2), 'Recall': (0.30, 0.60, 6, 2), 'F1': (0.20, 0.44, 6, 2)}),  # six intervals, two decimals in every panel
    }
    for s in ('s3', 's4', 's6', 's7', 's8', 's9'):
        jobs[s] = getattr(fig_supp, s)
    for stage in args.only.split(','):
        os.environ['FONT_SCALE'] = str(SUPP_FONT_SCALE.get(stage, 1))
        try:
            jobs[stage]()
            print(f'{stage}: done', flush=True)
        except FileNotFoundError as error:
            print(f'{stage}: skipped, missing input ({error.filename})', flush=True)


if __name__ == '__main__':
    main()
