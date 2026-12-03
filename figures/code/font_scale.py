"""Scale every text element of a Matplotlib figure just before it is saved.

The scale is read from the environment variable FONT_SCALE when ``savefig`` is called, so that a single driver
(``make_paper_figures.py``) can enlarge the text of each supplementary figure without touching layouts, line widths,
marker sizes or data.  A scale of 1 leaves the figure unchanged.
"""
import os

import matplotlib.figure as mf
import matplotlib.text as mt

_savefig = mf.Figure.savefig


def savefig(self, fname, *args, **kwargs):
    scale = float(os.environ.get('FONT_SCALE', '1'))
    if scale != 1 and not getattr(self, '_font_scaled', False):
        self.canvas.draw()  # make sure tick labels exist before they are scaled
        for text in self.findobj(mt.Text):
            if text.get_text().strip() and text.get_visible():
                text.set_fontsize(text.get_fontsize() * scale)
        self._font_scaled = True
    return _savefig(self, fname, *args, **kwargs)


mf.Figure.savefig = savefig
