"""Verify the task-3 synthesis formula against a full 20-DOF system.

The assignment specifies symbolic masses and stiffnesses only. All numerical
values below are arbitrary verification fixtures, not assignment conditions.
Only NumPy is required. No damping from tasks 1 or 2 is carried over.
"""

from pathlib import Path

import numpy as np


def stiffness(springs: np.ndarray, grounded: bool) -> np.ndarray:
    """Grounded chain: n springs / n nodes; free chain: n-1 springs / n nodes."""
    size = len(springs) if grounded else len(springs) + 1
    result = np.zeros((size, size))
    first_link = 1 if grounded else 0
    if grounded:
        result[0, 0] += springs[0]
    for link in range(first_link, len(springs)):
        left = link - 1 if grounded else link
        right = left + 1
        result[left, left] += springs[link]
        result[right, right] += springs[link]
        result[left, right] -= springs[link]
        result[right, left] -= springs[link]
    return result


def main() -> None:
    # Deliberately nonuniform fixtures, independent of previous assignments.
    masses = np.linspace(0.8, 1.6, 20)  # kg
    springs = np.linspace(7.0e4, 1.3e5, 20)  # N/m
    mass = np.diag(masses)
    full_k = stiffness(springs, grounded=True)
    masses1 = masses[:10].copy()
    masses2 = masses[9:].copy()
    masses1[-1] *= 0.5
    masses2[0] *= 0.5
    mass1, mass2 = np.diag(masses1), np.diag(masses2)
    k1 = stiffness(springs[:10], grounded=True)
    k2 = stiffness(springs[10:], grounded=False)

    # Restriction matrices map a compatible global displacement into each part.
    t1, t2 = np.eye(20)[:10], np.eye(20)[9:]
    np.testing.assert_allclose(t1.T @ mass1 @ t1 + t2.T @ mass2 @ t2, mass)
    np.testing.assert_allclose(t1.T @ k1 @ t1 + t2.T @ k2 @ t2, full_k)

    force = np.eye(20)[:, 4]  # Unit force at global node 5.
    rhs1 = np.eye(10)[:, [4, 9]]  # Forces at global nodes 5 and 10.
    rhs2 = np.eye(11)[:, 0]  # Force at global node 10.
    rows = []
    max_response_error = 0.0
    max_contact_error = 0.0
    for frequency in (0.7, 3.1, 8.3, 17.2, 29.4, 46.7, 81.3, 120.0):
        omega = 2 * np.pi * frequency
        dynamic = full_k - omega**2 * mass
        g1 = np.linalg.solve(k1 - omega**2 * mass1, rhs1)
        g2 = np.linalg.solve(k2 - omega**2 * mass2, rhs2)
        direct = np.linalg.solve(dynamic, force)
        denominator = g1[9, 1] + g2[0]
        contact_force = g1[9, 0] / denominator
        synthesized = g1[2, 0] - g1[2, 1] * contact_force
        np.testing.assert_allclose(synthesized, direct[2], rtol=1e-9, atol=1e-14)

        # Also solve the displayed 3-by-3 system independently.
        system = np.array([
            [1.0, 0.0, g1[9, 1]],
            [1.0, 0.0, -g2[0]],
            [0.0, 1.0, g1[2, 1]],
        ])
        x10, x3, reaction = np.linalg.solve(system, [g1[9, 0], 0.0, g1[2, 0]])
        np.testing.assert_allclose([x10, x3], direct[[9, 2]], rtol=1e-9, atol=1e-14)
        np.testing.assert_allclose(reaction, contact_force, rtol=1e-9, atol=1e-14)

        x1 = g1[:, 0] - g1[:, 1] * contact_force
        x2 = g2 * contact_force
        reconstructed = np.concatenate([x1, x2[1:]])
        np.testing.assert_allclose(reconstructed, direct, rtol=1e-9, atol=1e-14)
        relative = abs(synthesized - direct[2]) / abs(direct[2])
        contact_error = abs(x1[-1] - x2[0])
        max_response_error = max(max_response_error, relative)
        max_contact_error = max(max_contact_error, contact_error)
        rows.append(f"{frequency:7.1f} {direct[2]: .12e} {synthesized: .12e} {relative:.3e}")

    text = "\n".join([
        "モード解析特論 課題(3) 検算記録 / M243160 / i=5, l=3",
        "",
        "注意: 以下の質量・剛性・周波数は検算専用の任意値。課題の指定値ではない。",
        "非減衰20自由度系。m10を半分ずつに分割。分系2の節点番号は10から20。",
        "m = linspace(0.8, 1.6, 20) [kg]",
        "k = linspace(70000, 130000, 20) [N/m]",
        "Fr = Fr^(2) = -Fr^(1)",
        "X3/F5 = G1[3,5] - G1[3,10]*G1[10,5]/(G1[10,10]+G2[10,10])",
        "",
        "周波数[Hz] 全体系の直接解[m/N] 合成式[m/N] 相対誤差",
        *rows,
        "",
        f"最大相対誤差: {max_response_error:.6e}",
        f"結合点の最大変位不一致[m] (F5=1 N): {max_contact_error:.6e}",
        "質量・剛性の再結合、3元連立式、全20変位の直接解との一致: PASS",
        "分系2は自由支持のため、omega=0での逆行列は取らない。",
        "検算は選定した8周波数での数値確認であり、一般式の導出は本文に記す。",
    ]) + "\n"
    output_dir = Path(__file__).resolve().parent / "data"
    output_dir.mkdir(exist_ok=True)
    (output_dir / "verification.txt").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
