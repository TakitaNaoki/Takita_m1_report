"""Independent numerical checks for the detailed task-3 derivation.

All masses, spring constants, and frequencies are arbitrary verification
fixtures, not conditions specified in the assignment. Requires NumPy only.
This script does not import solve.py: stiffness is built as B.T @ diag(k) @ B.
"""

from pathlib import Path

import numpy as np


def incidence(size: int, fixed_left: bool) -> np.ndarray:
    """Map nodal displacements to spring extensions, with a free right end."""
    if fixed_left:
        return np.eye(size) - np.eye(size, k=-1)
    return np.eye(size - 1, size, k=1) - np.eye(size - 1, size)


def cofactor_h35(dynamic: np.ndarray, springs: np.ndarray) -> float:
    """H35 = k4*k5*theta2*psi6/theta20; indices in the formula are 1-based."""
    diagonal = np.diag(dynamic)
    theta = np.zeros(21)
    psi = np.zeros(22)
    theta[0], theta[1] = 1.0, diagonal[0]
    for j in range(2, 21):
        theta[j] = diagonal[j - 1] * theta[j - 1] - springs[j - 1] ** 2 * theta[j - 2]
    psi[21], psi[20] = 1.0, diagonal[19]
    for j in range(19, 0, -1):
        psi[j] = diagonal[j - 1] * psi[j + 1] - springs[j] ** 2 * psi[j + 2]
    return springs[3] * springs[4] * theta[2] * psi[6] / theta[20]


def relative_error(value: float, reference: float) -> float:
    return abs((value - reference) / reference)


def main() -> None:
    masses = np.linspace(0.8, 1.6, 20)
    springs = np.linspace(7.0e4, 1.3e5, 20)
    frequencies = (0.7, 3.1, 8.3, 17.2, 29.4, 46.7, 81.3, 120.0)
    b, b1, b2 = incidence(20, True), incidence(10, True), incidence(11, False)
    stiffness = b.T @ np.diag(springs) @ b
    stiffness1 = b1.T @ np.diag(springs[:10]) @ b1
    stiffness2 = b2.T @ np.diag(springs[10:]) @ b2
    masses1, masses2 = masses[:10].copy(), masses[9:].copy()
    masses1[-1] /= 2.0
    masses2[0] /= 2.0
    mass, mass1, mass2 = np.diag(masses), np.diag(masses1), np.diag(masses2)
    t1, t2 = np.eye(20)[:10], np.eye(20)[9:]
    np.testing.assert_allclose(t1.T @ stiffness1 @ t1 + t2.T @ stiffness2 @ t2, stiffness)
    np.testing.assert_allclose(t1.T @ mass1 @ t1 + t2.T @ mass2 @ t2, mass)

    rows = []
    maxima = np.zeros(4)
    for frequency in frequencies:
        omega2 = (2.0 * np.pi * frequency) ** 2
        dynamic = stiffness - omega2 * mass
        dynamic1 = stiffness1 - omega2 * mass1
        dynamic2 = stiffness2 - omega2 * mass2
        direct = np.linalg.inv(dynamic)
        g1, g2 = np.linalg.inv(dynamic1), np.linalg.inv(dynamic2)
        s = g1[9, 9] + g2[0, 0]
        h35 = g1[2, 4] - g1[2, 9] * g1[9, 4] / s
        h18_8 = g2[8, 0] * g1[9, 7] / s
        cofactor = cofactor_h35(dynamic, springs)
        sign, logdet = np.linalg.slogdet(dynamic)
        sign1, logdet1 = np.linalg.slogdet(dynamic1)
        sign2, logdet2 = np.linalg.slogdet(dynamic2)
        assert sign == sign1 * sign2 * np.sign(s), "Determinant signs disagree"
        # expm1 avoids loss of precision when the two log determinants agree.
        determinant_error = abs(np.expm1(logdet1 + logdet2 + np.log(abs(s)) - logdet))
        errors = np.array([
            relative_error(h35, direct[2, 4]),
            relative_error(h18_8, direct[17, 7]),
            determinant_error,
            relative_error(cofactor, direct[2, 4]),
        ])
        assert np.all(np.isfinite(errors)) and np.all(errors < 1.0e-8), (frequency, errors)
        maxima = np.maximum(maxima, errors)
        rows.append(
            f"{frequency:7.1f} {direct[2, 4]: .12e} {h35: .12e} "
            + " ".join(f"{error:.3e}" for error in errors)
        )

    static_direct = np.linalg.inv(stiffness)[2, 4]
    static_series = np.sum(1.0 / springs[:3])
    static_error = relative_error(static_direct, static_series)
    assert static_error < 1.0e-10

    low_rows = []
    force_errors, rigid_errors = [], []
    total_mass2 = masses2.sum()
    # Stay above extreme low frequencies where the free part becomes so ill
    # conditioned that floating-point roundoff obscures asymptotic convergence.
    for frequency in (0.1, 0.03, 0.01):
        omega2 = (2.0 * np.pi * frequency) ** 2
        g1 = np.linalg.inv(stiffness1 - omega2 * mass1)
        g2 = np.linalg.inv(stiffness2 - omega2 * mass2)
        force_ratio = g1[9, 4] / (g1[9, 9] + g2[0, 0])
        rigid_ratio = g2[0, 0] * (-omega2 * total_mass2)
        force_errors.append(abs(force_ratio))
        rigid_errors.append(abs(rigid_ratio - 1.0))
        low_rows.append(
            f"{frequency:8.3f} {force_ratio: .12e} {rigid_ratio: .12e} "
            f"{abs(force_ratio):.6e} {abs(rigid_ratio - 1.0):.6e}"
        )
    assert np.all(np.diff(force_errors) < 0.0)
    assert np.all(np.diff(rigid_errors) < 0.0)
    assert force_errors[-1] < 1.0e-5 and rigid_errors[-1] < 1.0e-5

    text = "\n".join([
        "モード解析特論 課題(3) 詳細解答の独立検算 / M243160 / i=5, l=3",
        "",
        "注意: 以下の質量・剛性・周波数は検算専用の任意値。課題の指定値ではない。",
        "solve.pyを読み込まず、ばね伸びの接続行列BからK=B^T diag(k) Bを独立に構築。",
        "左固定・右自由の非減衰20自由度鎖。分系1は節点1〜10、分系2は節点10〜20。",
        "分系のm10は各々m10/2。Fr=Fr^(2)=-Fr^(1)。添字は全体系の節点番号。",
        "m = linspace(0.8, 1.6, 20) [kg]",
        "k = linspace(70000, 130000, 20) [N/m]",
        "f = (0.7, 3.1, 8.3, 17.2, 29.4, 46.7, 81.3, 120.0) [Hz]",
        "S = G1[10,10] + G2[10,10]",
        "H35 = G1[3,5] - G1[3,10]*G1[10,5]/S",
        "元例題: H18,8 = G2[18,10]*G1[10,8]/S",
        "det(Dfull) = det(D1)*det(D2)*S",
        "余因子式: H35 = k4*k5*theta2*psi6/theta20",
        "theta0=1, theta1=d1, theta_j=d_j*theta_(j-1)-k_j^2*theta_(j-2)",
        "psi21=1, psi20=d20, psi_j=d_j*psi_(j+1)-k_(j+1)^2*psi_(j+2)",
        "d_jはDfullの第j対角成分。",
        "",
        "f[Hz] 直接H35[m/N] 合成H35[m/N] 相対誤差(H35, H18,8, 行列式, 余因子式)",
        *rows,
        "",
        f"H35合成式の最大相対誤差: {maxima[0]:.6e}",
        f"元例題H18,8の最大相対誤差: {maxima[1]:.6e}",
        f"行列式恒等式の最大相対誤差: {maxima[2]:.6e}",
        f"三重対角余因子式の最大相対誤差: {maxima[3]:.6e}",
        "行列式はslogdetで符号を別途照合し、|expm1(log|右辺|-log|左辺|)|を比較。",
        "上記4項目: 全8周波数で相対誤差 < 1e-8、行列式の符号一致: PASS",
        "質量・剛性の再結合: PASS",
        "",
        f"静的H35(0)の直接逆行列値: {static_direct:.12e} [m/N]",
        f"静的H35(0)=sum(j=1..3)1/k_j: {static_series:.12e} [m/N]",
        f"静的式の相対誤差: {static_error:.6e} (< 1e-10): PASS",
        "",
        f"分系2の総質量 M2=m10/2+sum(m11..m20)={total_mass2:.12e} [kg]",
        "低周波検算 (この3周波数も検算専用):",
        "f[Hz] Fr/F5 G2[10,10]*(-omega^2*M2) |Fr/F5| |G2[10,10]*(-omega^2*M2)-1|",
        *low_rows,
        "Fr/F5→0とG2[10,10]*(-omega^2*M2)→1: 両誤差が単調減少し最終値<1e-5: PASS",
        "自由支持の分系2についてomega=0で逆行列は取らない。",
        "低周波検算では丸め誤差の増幅を避け、0.1, 0.03, 0.01 Hzを用いる。",
        "以上は選定した周波数における数値検算であり、一般式の証明とは区別する。",
        "総合結果: PASS",
    ]) + "\n"
    output = Path(__file__).resolve().parent / "data" / "detail_verification.txt"
    output.parent.mkdir(exist_ok=True)
    output.write_text(text, encoding="utf-8")
    def tex_number(value: float) -> str:
        mantissa, exponent = f"{value:.4e}".split("e")
        return rf"${mantissa}\times10^{{{int(exponent)}}}$"

    tex = [
        r"\begin{center}",
        r"\begin{tabular}{lr}\toprule 比較対象 & 最大相対誤差\\\midrule",
        rf"本問の合成式と全体系の直接解 & {tex_number(maxima[0])}\\",
        rf"余因子式と全体系の直接解 & {tex_number(maxima[3])}\\",
        rf"例題の合成式と全体系の直接解 & {tex_number(maxima[1])}\\",
        r"\bottomrule\end{tabular}\end{center}",
        rf"静的応答は$H_{{3,5}}(0)=$ {tex_number(static_series)} $\mathrm{{m/N}}$であり，",
        rf"全体系の静的解との相対誤差は{tex_number(static_error)}であった。",
        r"また，低周波極限の確認結果は次のとおりである。",
        r"\begin{center}\begin{tabular}{rrr}\toprule",
        r"$f$ [Hz] & $|F_r/F_5|$ & $|{-\omega^2M_{2,\mathrm{tot}}G^{(2)}_{10-10}(\omega)}-1|$\\\midrule",
    ]
    for frequency, force_error, rigid_error in zip((0.1, 0.03, 0.01), force_errors, rigid_errors):
        tex.append(rf"{frequency:.2f} & {tex_number(force_error)} & {tex_number(rigid_error)}\\")
    tex.extend([
        r"\bottomrule\end{tabular}\end{center}",
        r"周波数を下げると二つの値はいずれも減少し，第8節の極限と整合した。",
    ])
    (output.parent / "detail_metrics.tex").write_text("\n".join(tex) + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
