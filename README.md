# A Clifford-augmented MPS for the open triangular antiferromagnet

The submitted state has energy **−298.5649444564983** on the $12\times12$ cluster with 385 bonds. The unmodified checker returned **Level A · L3 · 43.572 points**. The [transcript](check_output.txt) records the contraction of the two files in [submission](submission/).

| Quantity | Value |
|---|---:|
| Total energy, Pauli convention | −298.5649444564983 |
| Energy per site, spin convention | −0.518341917459 |
| Largest auxiliary dimension | 992 |
| Clifford gates | 497 |
| Maximum operator channels | 52 |
| Estimated real floating-point operations | 20,613,848,062,720 |
| [Tensor archive](submission/mps.npz) | 94,973,136 bytes |

## Comparison on the same graph

The benchmark takes the recurrent-network estimate of Moss et al. [2] as its reference. Multiplying their spin energy per site by $4\times144$ gives $-298.0691712$ in Pauli units. The submitted energy is lower by **0.4957732565**. The reference is a Monte Carlo estimate; the submitted value comes from deterministic tensor contraction. The benchmark lists a separate $D=3000$ DMRG result of $-296.677327164$, higher than this state by 1.8876172925.

The calculation combines a correlation-based site order, a Clifford change of basis [3], and cut-dependent MPS dimensions. After compression, five constrained optimization passes recovered energy lost to rounding. State preparation used four GPUs. The score reports checker replay, separate from the benchmark’s eight-core CPU-only search protocol.

## Reproduce the checks

Run from this directory:

```sh
shasum -a 256 -c SHA256SUMS
python3 -B verify.py
python3 -B verify.py --checker path/to/tests/check.py
```

The standard-library check verifies file hashes, array headers, site order, bond dimensions, gate targets, operator widths, contraction cost and recorded score. The last command also contracts the state using the original checker and NumPy.

[Energy derivation](Proof.md) · [Calculation log](log.md) · [Circuit](submission/clifford.txt) · [Checker verdict](trace/checker_verdict.json)

## References

1. Wu et al., “Variational benchmarks for quantum many-body problems,” *Science* **386**, 296–301 (2024). [DOI: 10.1126/science.adg9774](https://doi.org/10.1126/science.adg9774) · [arXiv:2302.04919](https://arxiv.org/abs/2302.04919).
2. Moss, Wiersema, Hibat-Allah, Carrasquilla and Melko, “Leveraging recurrence in neural network wavefunctions for large-scale simulations of Heisenberg antiferromagnets on the triangular lattice,” *Phys. Rev. B* **112**, 134449 (2025), Appendix I. [DOI: 10.1103/nh89-6jmf](https://doi.org/10.1103/nh89-6jmf) · [arXiv:2505.20406](https://arxiv.org/abs/2505.20406).
3. Qian, Huang and Qin, “Augmenting Density Matrix Renormalization Group with Clifford Circuits,” *Phys. Rev. Lett.* **133**, 190402 (2024). [DOI: 10.1103/PhysRevLett.133.190402](https://doi.org/10.1103/PhysRevLett.133.190402) · [arXiv:2405.09217](https://arxiv.org/abs/2405.09217).
