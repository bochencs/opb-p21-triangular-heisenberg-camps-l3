# Calculation log

## Site order and basis

The starting point was a 48-dimensional pilot on a spin-correlated dimer covering. A second pilot at dimension 160 supplied four-spin mutual information. The order search combined spin correlations and dimer mutual information with mixing coefficient 0.85, averaged reflection-related weights equally and used quartet strength 2. Three-site DMRG refined the seed before Bell encoding.

| Stage | Maximum dimension | Gates | Energy in Pauli units |
|---|---:|---:|---:|
| Bell coordinates | 48 | 287 | −291.1662506186 |
| Growth | 512 | 287 | −297.6496617278 |
| Growth | 1024 | 287 | −298.6491243570 |
| Fourteen further half-sweeps | 1024 | 287 | −298.7189157959 |
| Four-site search and six half-sweeps | 512 | 432 | −297.8119952767 |
| Energy-selected basis changes | 512 | 497 | −297.8301412909 |
| Regrowth through 640, 768 and 896 | 1024 | 497 | −298.7957712161 |
| Variable ranks, two growth and four fixed-rank passes | 992 | 497 | −298.5944446164 |

The two four-site passes changed 52 and 26 windows, respectively. The table reports optimization estimates. The lowest independently checked 1024-dimensional trial reached −298.7874175264586, but its 179,992,677-byte archive exceeded the publication limit. The 512-dimensional trials did not yield a verified L4 state.

## Compression and refinement

The variable-rank state contained 144,987,820 scalar entries before packing. A Schmidt-tail cutoff of $7\times10^{-7}$ removed weak directions. Pivoted row interpolation fixed selected rows to coordinate vectors. The remaining entries used power-of-two grids in blocks of 24 rows. The rounding metric incorporated both norm environments, with a budget proportional to the number of free entries and noise parameter $1.04\times10^{-5}$.

The archive uses bzip2 compression of dense binary64 arrays. The first three constrained half-sweeps used six Krylov vectors per update and a 94,995,000-byte working budget. Two further passes refined the rounded state. The last two columns track the same state at each step.

| Stage | Archive bytes | Energy |
|---|---:|---:|
| Initial packing | 92,439,409 | −298.5396058261 |
| Pass 1 | 94,293,221 | −298.5617208779 |
| Pass 2 | 94,273,786 | −298.5622680482 |
| Pass 3 | 94,278,564 | −298.5625336583 |
| Pass 4 | 94,964,292 | −298.5647606041 |
| Pass 5 | 94,973,136 | −298.5649444565 |

## Verification

The final tensor archive and circuit matched the original SHA-256 digests after transfer. The unmodified checker completed the local contraction in 120.6 seconds, returning Level A, L3 and 43.572 points. Its SHA-256 digest is `27c54daf9eabb42d9e0047dade43799c07b8b19758d0732649a3ac90756c7589`. The [verdict](trace/checker_verdict.json) reproduces the last line of the [transcript](check_output.txt) byte for byte.
