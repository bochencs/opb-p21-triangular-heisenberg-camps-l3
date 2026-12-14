# Variational certificate for the 144-site state

## Geometry and order

Label site $(x,y)$ by $12x+y$ with $0\le x,y<12$. Include each displacement $(1,0)$, $(0,1)$ and $(1,1)$ once whenever the endpoint lies inside the square. The open boundary gives $132+132+121=385$ undirected bonds. With spin up indexed by zero and spin down by one, the Hamiltonian is

$$
H=\sum_{\langle i,j\rangle}(X_iX_j+Y_iY_j+Z_iZ_j)
=4\sum_{\langle i,j\rangle}\mathbf S_i\cdot\mathbf S_j.
$$

The chain follows correlated groups rather than rows. A dimer covering grouped strongly anticorrelated spins. For dimers $a,b$, the pilot state supplied $I(a:b)=S(a)+S(b)-S(ab)$ from two- and four-spin reduced density matrices, with $S(\rho)=-\mathrm{Tr}(\rho\log\rho)$. A weighted matching paired 72 dimers into 36 quartets. The order search favored short separations for correlated groups. After the parity-coordinate rearrangement, the exact permutation `order` reads as follows, left to right and then top to bottom. Each number is a lattice label, not a chain index.

```text
120  11  10  23   9  35  22   8   7  21  20  34
 47  46  59  33  45  32  44  58  57  19  31   6
 18   5  17   4  16  30  43  29  42  71  83  70
 82  69  56  81  68  95  94  93  80  55  67  54
 66 107 106 119 118 131 143 130 142 105  92  79
 78  91 104 117 116 129 141 128 140 103  90 115
102  41  28  53  65   3  15   2  14  40  27  52
 39  26  38  51  64   1  13   0  12  25  24  37
 36  77  76  89  88  63  50  49  48  75  62  87
 74  61  73  60  72 101 114 100 113 127 139 126
138 125 137 112 124  86  85  99  98 111 110 123
122 136 135  97 109  84  96 121 134 108 133 132
```

Write $p_k$ for entry $k$. The real binary64 array `Ak` has shape $(D_k,2,D_{k+1})$ with $D_0=D_{144}=1$. For a physical bit string $s$, the inner state has amplitude

$$
\langle s|A\rangle=A_0^{s_{p_0}}A_1^{s_{p_1}}\cdots A_{143}^{s_{p_{143}}}.
$$

## Disentangling coordinates

On a pair, a controlled X followed by a Hadamard on its control maps the commuting observables $XX$ and $ZZ$ to single-bit $Z$ labels. Two controlled-X chains accumulate the two sets of labels modulo two. The terminal bits then specify the global products of $X$ and $Z$. Positive parities were imposed during the search, moving one factored qubit to the first chain position in the $|+\rangle$ basis; subsequent grid rounding introduced a small deviation from exact positive $X$ parity in the stored state (negative-$X$ parity weight $\approx 1.08\times 10^{-9}$), and the reported energy includes this deviation.

Adaptive changes on four consecutive encoded qubits redistributed entanglement across cuts. The first pass ranked real Clifford transformations by projected Schmidt tails; the next compared local energies after truncation. The [gate list](submission/clifford.txt) gives the resulting **decoding** circuit, including the parity and Bell transformations. Its 292 controlled X, 81 controlled Z, 97 Hadamard and 27 swap gates act on lattice labels. With the first line denoted by $G_1$, the physical state and the operator optimized in encoded coordinates are

$$
C=G_{497}\cdots G_1,\qquad |\psi\rangle=C|A\rangle,\qquad H'=C^\dagger H C.
$$

## Optimization and storage

At each two-site step, contract the left and right environments of $H'$ around a mixed-canonical center. The exterior bases are orthonormal, so minimizing the Rayleigh quotient of the center reduces to the lowest eigenpair of its effective Hamiltonian. A short Krylov projection approximated this eigenpair. Reshape the optimized center as a matrix with row index $(l,s)$ and column index $(t,r)$. For a split $U\Sigma V^\dagger$, keep the leading $D$ singular vectors and pass the singular values toward the next center. The discarded squared norm is $\sum_{j>D}\sigma_j^2$. Growth sweeps increased the available ranks; one-site sweeps refined the state at fixed ranks.

A dynamic program balanced discarded weights against the adjacent-rank storage cost $2D_kD_{k+1}$. For compression, pivot rows of a reshaped tensor formed a nonsingular matrix $B$. Replacing the tensor by $AB^{-1}$ and multiplying its neighbor by $B$ preserves their product and turns the pivot rows into coordinate vectors. Truncation and grid rounding, unlike this gauge change, alter the state. Constrained sweeps therefore reoptimized the rounded entries with the pivot rows fixed. The certificate uses the resulting stored arrays directly.

## Contraction and bound

Each Clifford conjugation takes a Hermitian Pauli string to a signed Hermitian Pauli string. Starting with each of the 1,155 terms of $H$, conjugate in reverse file order and arrange the letters in chain order. Group identical unfinished prefixes into shared operator channels. The resulting matrix product operator represents $H'$ exactly, with at most 52 channels and no operator truncation.

The checker carries a triangular factor into each successive tensor, performs reduced QR after combining the left and physical indices, and normalizes the final tensor. Denote the resulting tensors by $Q_k$ and the corresponding normalized state by $|Q\rangle$. For operator blocks $W_{k,ab}$, the left environment starts at the scalar identity in the initial channel and updates as

$$
L_{k+1,b}=\sum_{a,s,t}(W_{k,ab})_{st}(Q_k^s)^\dagger L_{k,a}Q_k^t.
$$

Expanding this recurrence sums all physical and auxiliary indices once. The terminal channel gives $\langle Q|H'|Q\rangle$. Since $C$ is unitary, expansion in an eigenbasis of $H$ gives the variational inequality

$$
E_0\le \sum_j E_j |\langle j|C|Q\rangle|^2
=\langle Q|H'|Q\rangle.
$$

The inequality and operator construction are exact. The numerical value is a binary64 evaluation, not an interval enclosure. Two runs on identical archive and circuit bytes returned $-298.5649444564985$ and $-298.5649444564983$. The [local transcript](check_output.txt) records the latter. At $D_{\max}=992$ this clears the L3 energy line $-298.1771712$ by $0.3877732565$. The checker estimates 20,613,848,062,720 operations, below the limit of $2\times10^{14}$.
