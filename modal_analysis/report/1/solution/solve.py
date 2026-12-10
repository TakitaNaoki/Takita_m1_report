"""Reproduce assignment 1: python solve.py (numpy, scipy, matplotlib required).

Run make afterwards to build the even report and detailed explanation.
"""
from pathlib import Path
import os
os.environ.setdefault('MPLCONFIGDIR', '/tmp/modal-matplotlib')
import numpy as np
from scipy.linalg import eigh
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
for d in ['figures', 'data']:
    Path(d).mkdir(exist_ok=True)
m = np.repeat([1.4, 1.2, 1.0], 10)
k = np.repeat([1.2e5, 1.0e5, 0.8e5], 10)
M = np.diag(m)
# Spring k[i] connects node i to node i+1; node 0 is fixed.
B = np.eye(30) - np.eye(30, k=-1)
K = B.T @ np.diag(k) @ B
lam, phi = eigh(K, M)
phi *= np.where(phi[0] < 0, -1, 1)
wn = np.sqrt(lam)
fn = wn / (2*np.pi)
zeta = 0.5e-4 * wn
np.savetxt('data/frequencies_damping.csv', np.c_[np.arange(1,31), fn, wn, zeta, np.full(30,.0025)], delimiter=',', header='mode,frequency_Hz,omega_rad_s,zeta_even,zeta_odd', comments='')
np.savetxt('data/modes.csv', np.c_[np.arange(1,31),phi], delimiter=',', header='mass,'+','.join(f'mode_{i}' for i in range(1,31)), comments='')
np.savez('data/modal_data.npz', M=M,K=K,phi=phi,omega=wn,frequency=fn)

orth_error = np.max(abs(phi.T @ M @ phi - np.eye(30)))
residual = np.linalg.norm(K@phi-M@phi@np.diag(lam))/np.linalg.norm(K@phi)
assert orth_error < 1e-12 and residual < 1e-12
assert np.all((fn > 0) & (fn < 100))

plt.rcParams.update({'font.size':10, 'axes.spines.top':False, 'axes.spines.right':False, 'savefig.bbox':'tight'})
fig, axes = plt.subplots(3,2,figsize=(7.1,8.2),sharex=True,sharey=True)
for r, ax in enumerate(axes.flat):
    ax.plot(np.arange(31),np.r_[0,phi[:,r]],'o-',color='#14618c',ms=3,lw=1.2)
    ax.axhline(0,color='0.4',lw=.6)
    ax.axvline(10.5,color='0.7',ls=':',lw=.8)
    ax.axvline(20.5,color='0.7',ls=':',lw=.8)
    ax.set_title(f'Mode {r+1}: {fn[r]:.6f} Hz')
    ax.set_xlim(0,30); ax.set_xticks([0,5,10,15,20,25,30]); ax.grid(alpha=.2)
    if r%2==0: ax.set_ylabel(r'$\phi_{ir}$ [kg$^{-1/2}$]')
    if r>=4: ax.set_xlabel('Mass index i (0: fixed wall)')
fig.tight_layout(h_pad=2)
fig.savefig('figures/modes.pdf'); plt.close(fig)

# Dense base grid plus local grids resolve even the narrow first resonance.
f = np.unique(np.r_[np.linspace(0,100,50001), fn,
    *[np.linspace(max(0,x-.12),x+.12,1601) for x in fn]])
w = 2*np.pi*f
numerator = phi[[9,19,29],:] * phi[29,:]
direct_errors = {}
for kind in ['even','odd']:
    damping = 1j*(1e-4*w[:,None]*lam if kind=='even' else .005*lam)
    den = lam[None,:]-w[:,None]**2+damping
    G = (1/den) @ numerator.T
    np.savetxt(f'data/frf_{kind}.csv',np.c_[f,abs(G)],delimiter=',',header='frequency_Hz,abs_G10_30_m_N,abs_G20_30_m_N,abs_G30_30_m_N',comments='')
    errors=[]
    for ff in [0,.1,fn[0],fn[5],37.123,90,100]:
        ww=2*np.pi*ff
        D=K-ww**2*M+1j*(1e-4*ww*K if kind=='even' else .005*K)
        direct=np.linalg.solve(D,np.eye(30)[:,29])[[9,19,29]]
        modal=numerator@(1/(lam-ww**2+1j*(1e-4*ww*lam if kind=='even' else .005*lam)))
        errors.append(np.linalg.norm(direct-modal)/np.linalg.norm(direct))
    direct_errors[kind]=max(errors)
    assert max(errors)<1e-8
    fig,axes=plt.subplots(3,2,figsize=(7.1,7.8),sharex='col')
    for i,l in enumerate([10,20,30]):
        for col,limit in enumerate([100,30]):
            ax=axes[i,col]
            idx=f<=limit
            ax.semilogy(f[idx],abs(G[idx,i]),lw=.9,color=['#14618c','#a35b16','#257551'][i])
            for ff in fn[fn<=limit]: ax.axvline(ff,color='0.6',ls=':',lw=.45,zorder=0)
            ax.set_xlim(0,limit)
            ax.set_ylim(([1e-14,1e-10,1e-7][i] if col==0 else 1e-8),1e0)
            ax.grid(alpha=.22,which='major')
            ax.set_ylabel(rf'$|G_{{{l},30}}|$ [m/N]')
            if i==0: ax.set_title('Full range: 0-100 Hz' if col==0 else 'Low frequencies: 0-30 Hz')
            if i==2: ax.set_xlabel('Frequency [Hz]')
    fig.tight_layout(h_pad=1.2)
    fig.savefig(f'figures/frf_{kind}.pdf'); plt.close(fig)


# Generated numerical tables are separate from the manually edited report prose.
table_dir = Path('contents/tables')
table_dir.mkdir(parents=True, exist_ok=True)
def macro(name, rows):
    return '\\newcommand{\\' + name + '}{\n' + '\n'.join(rows) + '\n}\n'
values = macro('ReportFrequencyRows', [f'{r+1} & {fn[r]:.6f} & {wn[r]:.6f} ' + r'\\' for r in range(6)])
values += macro('ReportModeRows', [str(i+1)+' & '+' & '.join(f'{v:.6f}' for v in phi[i,:6])+r'\\' for i in range(30)])
values += macro('ReportAllRows', [' & '.join(f'{r+1} & {fn[r]:.6f}' for r in [i,i+10,i+20])+r'\\' for i in range(10)])
for kind in ['even', 'odd']:
    rows = [f'{r+1} & {fn[r]:.6f} & {(zeta[r] if kind=="even" else .0025):.8f} & {100*(zeta[r] if kind=="even" else .0025):.6f} '+r'\\' for r in range(6)]
    values += macro('ReportDampingRows'+kind.title(), rows)
(table_dir/'report_values.tex').write_text(values)
Path('data/verification.txt').write_text(f'mass orthogonality max error: {orth_error:.6e}\neigenproblem relative residual: {residual:.6e}\nFRF direct/modal relative errors: {direct_errors}\n')
print('first six frequencies [Hz]:',fn[:6])
print('first six viscous damping ratios:',zeta[:6])
print('maximum frequency [Hz]:',fn[-1])
print(Path('data/verification.txt').read_text())
