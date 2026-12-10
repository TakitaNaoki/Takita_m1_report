"""Build LaTeX tables for explanation_even.tex from saved calculation data."""
from pathlib import Path
import numpy as np

root = Path(__file__).resolve().parent
a = np.loadtxt(root / 'data/frequencies_damping.csv', delimiter=',', skiprows=1)
p = np.loadtxt(root / 'data/modes.csv', delimiter=',', skiprows=1)[:, 1:]
rows = '\n'.join(
    f'{r+1} & {a[r,1]:.6f} & {a[r,2]:.6f} & {a[r,3]:.8f}' + r'\\'
    for r in range(6)
)
modes = '\n'.join(
    f'{i+1} & ' + ' & '.join(f'{v:.6f}' for v in p[i,:6]) + r'\\'
    for i in range(30)
)
residues = '\n'.join(
    f'{r+1} & ' + ' & '.join(f'{p[i,r]*p[29,r]:.7f}' for i in [9,19,29]) + r'\\'
    for r in range(6)
)
text = r'\newcommand{\FrequencyRows}{' + rows + '}\n'
text += r'\newcommand{\ModeRows}{' + modes + '}\n'
text += r'\newcommand{\ResidueRows}{' + residues + '}\n'
(root / 'contents/tables').mkdir(parents=True, exist_ok=True)
(root / 'contents/tables/detail_values.tex').write_text(text)
print('Wrote contents/tables/detail_values.tex')
