"""Rebuild the experiment, verify the main results and draw all nine figures."""
from pathlib import Path
import subprocess
import sys
import csv
from math import isclose

root = Path(__file__).resolve().parent

def run():
    for script in ('simulate.py', 'chain.py', 'plot.py'):
        subprocess.run([sys.executable, str(root / script)], cwd=root, check=True)
    with (root / 'data/results.csv').open(newline='') as f:
        rows = list(csv.DictReader(f))
    for name in ('time_exact', 'time_sim'):
        assert min(rows, key=lambda x: float(x[name]))['cap'] == '4'
    assert isclose(float(rows[4]['time_sim']), 9.741046)
    assert isclose(float(rows[5]['diff_vs_4']), 0.064446)
    for name in ('workflow','threshold','states','constant','duration','policy','convergence','surface','map'):
        assert (root / 'figures' / (name + '.pdf')).stat().st_size > 1000
    print('Verified all nine figures and the four-attempt optimum.')

if __name__ == '__main__':
    run()
