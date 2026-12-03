"""Variables used to derive the dementia classification (Langa-Weir), shared by the preprocessing notebooks.

They are excluded from the predictor set to prevent data leakage.
"""

SELF_DEM_COLS = [
    'imrc',   # immediate recall of a list of 10 words
    'dlrc',   # delayed recall of a list of 10 words
    'ser7',   # serial 7s subtraction
    'bwc20',  # backward counting from 20
]
PROXY_DEM_COLS = [
    'prmem',   # proxy rating of the respondent's memory
    'iadl5a',  # any difficulty in five IADLs
    'prfin',   # interviewer's assessment of difficulty completing the interview
]
