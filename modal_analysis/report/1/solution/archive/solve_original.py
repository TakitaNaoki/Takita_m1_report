"""Reproduce assignment 1: python solve.py (numpy, scipy, matplotlib required).

Run xelatex report_even.tex and xelatex report_odd.tex in this directory afterwards.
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

freq_rows='\n'.join(f'{r+1} & {fn[r]:.6f} & {wn[r]:.6f} '+r'\\' for r in range(6))
mode_rows='\n'.join(str(i+1)+' & '+' & '.join(f'{v:.6f}' for v in phi[i,:6])+r'\\' for i in range(30))
all_rows='\n'.join(' & '.join(f'{r+1} & {fn[r]:.6f}' for r in [i,i+10,i+20])+r'\\' for i in range(10))
preamble=r'''\documentclass[a4paper,11pt]{article}
\usepackage[margin=22mm]{geometry}
\usepackage{fontspec,xeCJK}
\setCJKmainfont{HaranoAjiMincho-Regular.otf}[BoldFont=HaranoAjiMincho-Bold.otf]
\setCJKsansfont{HaranoAjiGothic-Medium.otf}
\usepackage{amsmath,amssymb,booktabs,graphicx,array,fancyhdr}
\usepackage[colorlinks=true,urlcolor=blue]{hyperref}
\setlength{\parindent}{1em}\setlength{\parskip}{5pt}
\pagestyle{fancy}\fancyhf{}\fancyhead[L]{\small モード解析特論　課題(1)}\fancyfoot[C]{\thepage}
\setlength{\headheight}{15pt}
\newcommand{\T}{^{\mathsf T}}
\begin{document}
'''
common1=r'''\begin{center}{\LARGE モード解析特論　課題(1)}\\[5pt]
{\large 30自由度系の固有値解析と周波数応答}\end{center}
\section*{1. 非減衰系の運動方程式と固有振動数}
右向きを変位の正方向とし，$\boldsymbol{x}=(x_1,\ldots,x_{30})\T$ とする。
図の左端を固定端 $x_0=0$，右端を自由端とする。ばね $k_i$ は節点 $i-1$ と $i$ を接続する。
運動方程式は
\begin{align*}
m_i\ddot x_i+k_i(x_i-x_{i-1})+k_{i+1}(x_i-x_{i+1})&=0\quad(1\le i\le29),\\
m_{30}\ddot x_{30}+k_{30}(x_{30}-x_{29})&=0.
\end{align*}
したがって，$\boldsymbol{M}\ddot{\boldsymbol{x}}+\boldsymbol{K}\boldsymbol{x}=\boldsymbol{0}$ であり，
\[
\boldsymbol{M}=\operatorname{diag}(\underbrace{1.4,\ldots,1.4}_{10},\underbrace{1.2,\ldots,1.2}_{10},\underbrace{1.0,\ldots,1.0}_{10})\quad[\mathrm{kg}],
\]
\[
\boldsymbol{K}=\begin{bmatrix}
k_1+k_2&-k_2&&&0\\
-k_2&k_2+k_3&-k_3&&\\
&\ddots&\ddots&\ddots&\\
&&-k_{29}&k_{29}+k_{30}&-k_{30}\\
0&&&-k_{30}&k_{30}
\end{bmatrix}.
\]
ここで $k_{1:10}=1.2\times10^5$，$k_{11:20}=1.0\times10^5$，
$k_{21:30}=0.8\times10^5\ \mathrm{N/m}$ である。右下成分は $k_{30}$ となる。

一般化固有値問題
\[
\boldsymbol{K}\boldsymbol{\phi}^{(r)}=\omega_r^2\boldsymbol{M}\boldsymbol{\phi}^{(r)},
\qquad f_r=\frac{\omega_r}{2\pi}
\]
を解き，$f_r$ の昇順に並べた。講義資料の式(7.7)に従って
\[
\boldsymbol{\phi}^{(r)}=\frac{\boldsymbol{v}^{(r)}}{\sqrt{\boldsymbol{v}^{(r)\mathsf T}\boldsymbol{M}\boldsymbol{v}^{(r)}}},
\qquad\boldsymbol{\phi}^{(r)\mathsf T}\boldsymbol{M}\boldsymbol{\phi}^{(r)}=1
\]
と質量正規化する。全体の符号は第1成分が正になるように統一した。
\begin{center}
\begin{tabular}{rrr}\toprule 次数 $r$ & $f_r$ [Hz] & $\omega_r$ [rad/s]\\\midrule
'''+freq_rows+r'''
\bottomrule\end{tabular}\end{center}
\newpage
\section*{2. 1次から6次のモードベクトル}
表の各列が $\boldsymbol{\phi}^{(r)}$ に対応する。単位は $\mathrm{kg}^{-1/2}$，数値は小数点以下6桁で示す。
正規化は丸める前の数値に対して行った。全成分の符号を同時に反転しても同じモードを表す。
\begin{center}\small\renewcommand{\arraystretch}{1.12}
\begin{tabular}{r*{6}{r}}\toprule
質点 $i$ & $\phi_i^{(1)}$ & $\phi_i^{(2)}$ & $\phi_i^{(3)}$ & $\phi_i^{(4)}$ & $\phi_i^{(5)}$ & $\phi_i^{(6)}$\\\midrule
'''+mode_rows+r'''
\bottomrule\end{tabular}\end{center}
\newpage
\section*{3. モード形状}
横軸を質点番号，縦軸を質量正規化したモード成分として示す。節点0は固定端である。
各点は離散的な質点の成分を表し，線は形状を見やすくするために結んだ。
\begin{center}\includegraphics[width=\textwidth,height=.77\textheight,keepaspectratio]{figures/modes.pdf}\end{center}
\noindent 図1　1次から6次のモード形状。点線は質量・ばね定数の領域境界を示す。
1次は全質点が同符号で変位し，高次になるほど符号の反転が増える。
\newpage
'''
for kind in ['even','odd']:
    even=kind=='even'
    case='偶数' if even else '奇数'
    model='比例粘性減衰' if even else '比例ヒステリシス減衰'
    damp_rows='\n'.join(f'{r+1} & {fn[r]:.6f} & {(zeta[r] if even else .0025):.8f} & {100*(zeta[r] if even else .0025):.6f} '+r'\\' for r in range(6))
    damping_explain=(r'''減衰行列を $\boldsymbol{C}=\beta_p\boldsymbol{K}$，$\beta_p=10^{-4}\ \mathrm{s}$ とする。
質量正規化したモード行列を $\boldsymbol{\Phi}$ とすると，
\[
\boldsymbol{\Phi}\T\boldsymbol{C}\boldsymbol{\Phi}=\beta_p\operatorname{diag}(\omega_r^2),
\qquad 2\zeta_r\omega_r=\beta_p\omega_r^2.
\]
よって，講義資料の式(7.44)と同様に
\[\boxed{\zeta_r=\frac{\beta_p\omega_r}{2}=10^{-4}\pi f_r}\]
となり，高次ほどモード減衰比が大きくなる。'''
    if even else r'''減衰行列を $\boldsymbol{C}(\omega)=(\beta_s/\omega)\boldsymbol{K}$，$\beta_s=5\times10^{-3}$ とする。
モード減衰係数は $c_r(\omega)=\beta_s\omega_r^2/\omega$ なので，
\[
\zeta_r(\omega)=\frac{c_r(\omega)}{2\omega_r}=\frac{\beta_s\omega_r}{2\omega}.
\]
講義資料の式(7.46)，(7.47)に従い，共振点付近の等価粘性減衰比を $\omega=\omega_r$ で評価すると，
\[\boxed{\zeta_r=\frac{\beta_s}{2}=0.0025}\]
となる。これは共振点での等価値である。周波数応答には下記のヒステリシス減衰の式をそのまま用いる。''')
    denominator=r'\omega_r^2-\omega^2+j\beta_p\omega\omega_r^2' if even else r'\omega_r^2-\omega^2+j\beta_s\omega_r^2'
    dynamic=r'\boldsymbol{K}-\omega^2\boldsymbol{M}+j\beta_p\omega\boldsymbol{K}' if even else r'(1+j\beta_s)\boldsymbol{K}-\omega^2\boldsymbol{M}'
    page4=r'\section*{4. モード減衰比（学籍番号が'+case+'の場合）}\n'+damping_explain+r'''
\begin{center}\begin{tabular}{rrrr}\toprule 次数 $r$ & $f_r$ [Hz] & $\zeta_r$ & $100\zeta_r$ [\%]\\\midrule
'''+damp_rows+r'''
\bottomrule\end{tabular}\end{center}
\noindent\small 注：設問(2)は「1次から6次」と括弧内の $i=1,\ldots,5$ が一致しないため，6次まで示した。\normalsize
\section*{5. 周波数応答関数の導出}
調和外力の振幅ベクトルを $\boldsymbol{F}=\boldsymbol{e}_{30}F_{30}$ とし，
$\boldsymbol{x}(t)=\boldsymbol{X}(j\omega)e^{j\omega t}$ を代入すると，
\[
\boldsymbol{D}(\omega)\boldsymbol{X}=\boldsymbol{e}_{30}F_{30},\qquad
\boldsymbol{D}(\omega)='''+dynamic+r'''.
\]
$\boldsymbol{X}=\sum_{r=1}^{30}\boldsymbol{\phi}^{(r)}q_r$ と展開し，モードの直交性を用いると，
\[
q_r=\frac{\phi_{30}^{(r)}F_{30}}{'''+denominator+r'''}.
\]
したがって，求める3つの周波数応答関数は
\[
\boxed{G_{l,30}(j\omega)=\frac{X_l}{F_{30}}=
\sum_{r=1}^{30}\frac{\phi_l^{(r)}\phi_{30}^{(r)}}{'''+denominator+r'''}}
\quad(l=10,20,30).
\]
変位応答は $x_l(t)=F_{30}G_{l,30}(j\omega)e^{j\omega t}$ であり，実際の変位はその実部で表される。
gainは $|G_{l,30}|$ [m/N] とした。
\newpage
\section*{6. 周波数応答の計算結果}
'''+model+r'''について，30モードすべてを重ね合わせた結果を図2に示す。
横軸は $f=\omega/(2\pi)$ [Hz]，縦軸はgainの対数目盛である。
\begin{center}\includegraphics[width=\textwidth,height=.72\textheight,keepaspectratio]{figures/frf_'''+kind+r'''.pdf}\end{center}
\noindent 図2　30番質点加振に対する10，20，30番質点の周波数応答。
左列は0--100 Hz，右列は0--30 Hzの拡大。縦点線は非減衰固有振動数を示す。

共振の現れ方は $\phi_l^{(r)}\phi_{30}^{(r)}$ の値に依存し，同じ固有振動数でも観測点によりピークの大きさが異なる。
伝達応答では各モードの寄与が相殺され，反共振による谷が現れる。
'''+(r'比例粘性減衰では減衰比が高次ほど大きくなり，高周波域の共振は低周波域より幅広くなる。' if even else r'比例ヒステリシス減衰では共振点での等価減衰比が各次数で同じであり，高次でも比較的鋭い共振が現れる。')+r'''
\newpage
\section*{付録：全30次の固有振動数と計算の確認}
\begin{center}\begin{tabular}{rr rr rr}\toprule
次数 & $f_r$ [Hz] & 次数 & $f_r$ [Hz] & 次数 & $f_r$ [Hz]\\\midrule
'''+all_rows+r'''
\bottomrule\end{tabular}\end{center}
全30個の固有振動数は0--100 Hzに含まれ，剛体モード（0 Hz）は存在しない。
質量正規化と固有値方程式について，丸め前の数値を用いて
\[
\max_{r,s}|(\boldsymbol{\Phi}\T\boldsymbol{M}\boldsymbol{\Phi}-\boldsymbol{I})_{rs}|<10^{-12},
\qquad
\frac{\|\boldsymbol{K}\boldsymbol{\Phi}-\boldsymbol{M}\boldsymbol{\Phi}\operatorname{diag}(\omega_r^2)\|_F}{\|\boldsymbol{K}\boldsymbol{\Phi}\|_F}<10^{-12}
\]
を確認した。また，複数の周波数（1次・6次の固有振動数を含む）でモード重ね合わせによる応答を
$\boldsymbol{D}(\omega)\boldsymbol{X}=\boldsymbol{F}$ の直接解と照合し，相対誤差が $10^{-8}$ 未満であることを確認した。

周波数刻みは基本0.002 Hzとし，各固有振動数の前後0.12 Hzをさらに0.00015 Hz刻みで補間した。
計算にはPython（NumPy，SciPy，Matplotlib）を用いた。
'''+(r'0 Hzでは $G_{l,30}(0)=(\boldsymbol{K}^{-1})_{l,30}=\sum_{i=1}^{l}1/k_i$ となる。' if even else r'ヒステリシス減衰の定義は $\omega>0$ に対するものである。図の0 Hzの値は $\omega\to0^+$ の極限とし，$G_{l,30}(0^+)=(\boldsymbol{K}^{-1})_{l,30}/(1+j\beta_s)$ を用いた。')+r'''
\section*{参照資料}
\begin{itemize}
\item 「2026年度後期1 モード解析特論 課題(1)」：系の構成・数値条件・設問。
\item 授業資料「第07章 多自由度減衰系の強制振動」：式(7.6)，(7.7)，(7.17)，(7.34)--(7.39)，(7.44)，(7.47)。
\end{itemize}
\end{document}
'''
    Path(f'report_{kind}.tex').write_text(preamble+common1+page4)

Path('data/verification.txt').write_text(f'mass orthogonality max error: {orth_error:.6e}\neigenproblem relative residual: {residual:.6e}\nFRF direct/modal relative errors: {direct_errors}\n')
print('first six frequencies [Hz]:',fn[:6])
print('first six viscous damping ratios:',zeta[:6])
print('maximum frequency [Hz]:',fn[-1])
print(Path('data/verification.txt').read_text())
