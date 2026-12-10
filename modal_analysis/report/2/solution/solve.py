"""Assignment 2. Reproduce with python3 solve.py; numpy and matplotlib required."""
from pathlib import Path
import os
os.environ.setdefault('MPLCONFIGDIR', '/tmp/modal2-mpl')
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
for d in ('data', 'figures'): Path(d).mkdir(exist_ok=True)
m = np.repeat([1.4, 1.2, 1.0], 10)
k = np.repeat([1.2e5, 1e5, .8e5], 10)
M = np.diag(m)
B = np.eye(30)-np.eye(30, k=-1)
K = B.T @ np.diag(k) @ B
s = np.diag(1/np.sqrt(m))
lam, v = np.linalg.eigh(s @ K @ s)
phi = s @ v
wn = np.sqrt(lam)
fn = wn/(2*np.pi)
beta = 1e-4
f = np.unique(np.r_[np.linspace(0,30,60001), fn[fn<=30],
                    *[np.linspace(x-.05,x+.05,2001) for x in fn[fn<=30]]])
w = 2*np.pi*f
terms = phi[29]**2/(lam-w[:,None]**2+1j*beta*w[:,None]*lam)
exact = terms.sum(axis=1)
curves, residuals = [], []
checks = []
for q in (6,15):
    p = phi[:,:q]
    R = np.linalg.solve(K,np.eye(30)-M@p@p.T)
    r = R[29,29]
    tail = np.sum(phi[29,q:]**2/lam[q:])
    assert np.isclose(r,tail,rtol=1e-9,atol=1e-15)
    residuals.append(r)
    curves.extend([terms[:,:q].sum(axis=1), terms[:,:q].sum(axis=1)+r])
    checks.append(f'q={q}: R30,30={r:.15e}; modal tail={tail:.15e}')
assert np.max(abs(phi.T@M@phi-np.eye(30)))<1e-12
direct_errors=[]
for ff in np.r_[np.linspace(0,30,101),fn[fn<=30]]:
    ww=2*np.pi*ff
    g=np.linalg.solve(K-ww**2*M+1j*beta*ww*K,np.eye(30)[:,29])[29]
    gm=np.sum(phi[29]**2/(lam-ww**2+1j*beta*ww*lam))
    direct_errors.append(abs(g-gm)/abs(g))
assert max(direct_errors)<1e-8
labels=['(1) 6 modes','(2) 6 modes + residual','(3) 15 modes','(4) 15 modes + residual']
colors=['#b44529','#197b64','#a05c14','#4f65a4']
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
fig,axs=plt.subplots(2,2,figsize=(7.1,6),sharex=True,sharey=True)
for i,ax in enumerate(axs.flat):
    ax.semilogy(f,abs(exact),color='black',lw=1.3,label='Exact (30 modes)')
    ax.semilogy(f,abs(curves[i]),color=colors[i],lw=1,ls='--',label=labels[i])
    ax.set(xlim=(0,30),ylim=(1e-7,.2),xlabel='Frequency [Hz]',ylabel='Gain [m/N]')
    ax.grid(alpha=.25);ax.legend(fontsize=8,loc='upper right')
fig.tight_layout();fig.savefig('figures/comparison.pdf');plt.close(fig)
fig,axs=plt.subplots(2,1,figsize=(7.1,5.6),sharex=True)
metrics=[]
for i,g in enumerate(curves):
    e=100*abs(abs(g)-abs(exact))/abs(exact)
    ec=100*abs(g-exact)/abs(exact)
    im=np.argmax(e)
    metrics.append([e[0],e[-1],e[im],f[im],np.sqrt(np.trapezoid(e**2,f)/30),ec.max()])
    axs[0].plot(f,e,color=colors[i],label=labels[i],lw=1)
    axs[1].semilogy(f,np.maximum(e,1e-10),color=colors[i],lw=1)
for ax in axs:
    ax.set(ylabel='Gain relative error [%]',xlim=(0,30));ax.grid(alpha=.25)
axs[0].legend(fontsize=8,ncol=2);axs[1].set(xlabel='Frequency [Hz]',ylim=(1e-5,1e3))
fig.tight_layout();fig.savefig('figures/errors.pdf');plt.close(fig)
np.savetxt('data/frf.csv',np.c_[f,abs(exact),*[abs(g) for g in curves]],delimiter=',',header='frequency_Hz,exact_m_N,case1_m_N,case2_m_N,case3_m_N,case4_m_N',comments='')
np.savetxt('data/metrics.csv',metrics,delimiter=',',header='error_0_pct,error_30_pct,max_gain_error_pct,f_at_max_Hz,rms_gain_error_pct,max_complex_error_pct',comments='')
def rows(a): return '\n'.join(' & '.join(str(x) for x in row)+r' \\' for row in a)
Path('data/tables.tex').write_text(
    r'\newcommand{\MetricRows}{'+rows([[i+1,*[f'{x:.4f}' for x in row[:5]]] for i,row in enumerate(metrics)])+'}\n'+
    r'\newcommand{\ResidualRows}{'+rows([[q,f'{r:.8e}',f'{100*r/np.sum(1/k):.5f}',f'{fn[q]:.6f}',f'{30/fn[q]:.4f}'] for q,r in zip((6,15),residuals)])+'}\n'+
    r'\newcommand{\FrequencyRows}{'+rows([[i+1,f'{fn[i]:.6f}',f'{beta*wn[i]/2:.7f}'] for i in range(6)])+'}\n')
Path('data/verification.txt').write_text('\n'.join(checks)+f'\nMax direct/modal relative error: {max(direct_errors):.6e}\nStatic compliance: {np.sum(1/k):.15e}\nGrid count: {len(f)}\n'+str(np.array(metrics)))
print(Path('data/verification.txt').read_text())
