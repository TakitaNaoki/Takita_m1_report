"""Assignment 4: exact and Craig-Bampton eigenfrequencies; NumPy only."""
from pathlib import Path
import numpy as np
import csv
P=Path(__file__).resolve().parent; D=P/'data'; D.mkdir(exist_ok=True)
m=np.r_[np.full(10,1.4),np.full(10,1.2)]
k=np.r_[np.full(10,1.2e5),np.full(10,1.e5)]
M=np.diag(m); K=np.zeros((20,20)); K[0,0]=k[0]
for j in range(1,20):
    K[j-1:j+1,j-1:j+1]+=k[j]*np.array([[1.,-1.],[-1.,1.]])
def eig(K,M):
    L=np.linalg.cholesky(M)
    A=np.linalg.solve(L,K); A=np.linalg.solve(L,A.T).T
    w,U=np.linalg.eigh((A+A.T)/2)
    return w,np.linalg.solve(L.T,U)
w,V=eig(K,M); exact=np.sqrt(w)/(2*np.pi)
# Separate subsystem matrices in their physical ordering.
M1=np.diag(np.r_[m[:9],m[9]/2]); M2=np.diag(np.r_[m[9]/2,m[10:]])
K1=np.zeros((10,10)); K1[0,0]=k[0]
for j in range(1,10): K1[j-1:j+1,j-1:j+1]+=k[j]*np.array([[1.,-1.],[-1.,1.]])
K2=np.zeros((11,11))
for j in range(1,11): K2[j-1:j+1,j-1:j+1]+=k[j+9]*np.array([[1.,-1.],[-1.,1.]])
Ma=np.zeros_like(M); Ka=np.zeros_like(K)
Ma[:10,:10]+=M1; Ma[9:,9:]+=M2; Ka[:10,:10]+=K1; Ka[9:,9:]+=K2
assert np.allclose(M,Ma) and np.allclose(K,Ka)
_,phi1=eig(K1[:9,:9],M1[:9,:9]); _,phi2=eig(K2[1:,1:],M2[1:,1:])
psi1=np.linalg.solve(K1[:9,:9],-K1[:9,9]); psi2=np.linalg.solve(K2[1:,1:],-K2[1:,0])
assert np.allclose(psi1,np.arange(1,10)/10) and np.allclose(psi2,1)
results=[]
for a,b in [(9,10),(7,6),(5,3)]:
    T=np.zeros((20,a+b+1)); T[:9,:a]=phi1[:,:a]; T[:9,-1]=psi1; T[9,-1]=1
    T[10:,a:a+b]=phi2[:,:b]; T[10:,-1]=psi2
    Mr=T.T@M@T; Kr=T.T@K@T
    wr,Vr=eig(Kr,Mr); fr=np.sqrt(wr)/(2*np.pi)
    err=100*(fr/exact[:len(fr)]-1); results.append((fr,err))
    assert np.all(err>-1.e-8)
    np.savez(D/f'pattern_{a}_{b}.npz',T=T,M=Mr,K=Kr,frequency=fr,error_percent=err)
assert np.max(np.abs(results[0][0]-exact))<1.e-9
res=np.linalg.norm(K@V-M@V@np.diag(w))/np.linalg.norm(K@V)
with (D/'frequencies.csv').open('w') as f:
    out=csv.writer(f); out.writerow(['mode','exact_Hz','pattern1_Hz','pattern1_error_percent','pattern2_Hz','pattern2_error_percent','pattern3_Hz','pattern3_error_percent'])
    for i in range(20):
        row=[i+1,exact[i]]
        for fr,err in results: row.extend([fr[i],err[i]] if i<len(fr) else ['', ''])
        out.writerow(row)
rows=[]
for i in range(20):
    row=[str(i+1),f'{exact[i]:.5f}']
    for fr,err in results: row.extend([f'{fr[i]:.5f}',f'{(0.0 if abs(err[i])<1e-8 else err[i]):.4f}'] if i<len(fr) else ['--','--'])
    rows.append(' & '.join(row)+r' \\')
(D/'table.tex').write_text('\n'.join(rows))
log=f'Full eigenproblem relative residual: {res:.3e}\nPattern 1 max absolute difference Hz: {np.max(np.abs(results[0][0]-exact)):.3e}\nSubsystem mass/stiffness assembly: PASS\nStatic constraints psi1=i/10, psi2=1: PASS\nRitz eigenvalues >= exact: PASS\n'
for i,(fr,err) in enumerate(results,1):
    log+=f'Pattern {i}: DOF={len(fr)}; max error={max(err):.6f}%; first mode={fr[0]:.8f} Hz\n'
(D/'verification.txt').write_text(log)
np.savez(D/'full_system.npz',M=M,K=K,frequencies=exact,modes=V)
print(log); print((D/'frequencies.csv').read_text())

(P/'report.tex').write_text((P/'report_template.tex').read_text().replace('%% FREQUENCY_TABLE %%', (D/'table.tex').read_text()))
