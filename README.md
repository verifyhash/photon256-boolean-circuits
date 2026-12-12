# PHOTON-256 & PHOTON-256^-1 Zero-NOT Boolean Circuits: Min-Gate 29,376g (-32.79% vs Mandal), Round-Structured AD=24 & Nibble-Factored Kraft-Optimal GD=84

Fourteen verified straight-line Boolean circuits strictly over the 2-input gate basis `{AND, XOR, XNOR}` (**zero `NOT` gates, zero constant-1 wire, zero `OR`/`NOR`/`NAND` gates, zero dead gates**) for the **12-round, 256-bit `PHOTON-256` permutation** and its inverse **`PHOTON-256^-1`** — the cryptographic core of the **NIST Lightweight Cryptography (LWC) finalist `PHOTON-Beetle`** (Guo, Peyrin, & Poschmann, CRYPTO 2011; Bao et al., PHOTON-Beetle v1.0).

## Headline Verified Results (Head-to-Head vs Mandal UNB NIST-LWC Baseline)

Direct comparison against Kalikinkar Mandal's published UNB NIST-LWC Bristol circuit [`photon_perm_circ.txt`](https://www.cs.unb.ca/~kmandal/nistlwc/circuits/photon_perm_circ.txt) (independently parsed and bit-exact verified on `0^256 -> 10619570...60d2275e`: **`43,706` gates = `3,072` AND + `35,136` XOR + `5,498` INV, `GD = 233`, `AD = 36`**):

- **`photon256_min_gate` (Min-Gate & Round-Structured Min-AND):** **`29,376` gates (`-14,330` / `-32.79%`)**, **`3,072` AND** (matches round-structured minimum `768 * 4 = 3,072`), **`GD = 170` (`-27.04%`)**, **`AD = 24` (`-33.33%`)**, **`0` NOT** — strictly improves on total gates, gate depth, AND depth, and `NOT` count simultaneously at identical lowest AND count in this release.
- **`photon256_min_and_gd108` (Min-AND Low-GD via Quadratic Cancellation):** **`35,067` gates (`-8,639` / `-19.77%`)**, exact **`3,072` AND**, **`GD = 108` (`12 * 9`, `-53.65%`, `2.16x` shallower)**, **`AD = 24` (`-33.33%`)**, **`0` NOT** — also strictly improves on total gates, `GD`, `AD`, and `NOT` count simultaneously at the exact `3,072`-AND floor.
- **`photon256_gd96` (Balanced Low-GD Frontier):** **`36,802` gates (`-6,904` / `-15.80%`)**, **`GD = 96` (`12 * 8`, `-58.80%`, `2.43x` shallower)**, **`AD = 24` (`-33.33%`)**, **`0` NOT**, trading `+1,547` ANDs (`4,619` vs `3,072`) for `-12` gate levels below `photon256_min_and_gd108`.
- **`photon256_min_gd` (Exact Nibble-Factored Kraft-Optimal `GD = 84`):** **`52,249` gates**, **`GD = 84` (`12 * 7`, `-63.95%`, `2.77x` shallower)**, **`AD = 24` (`-33.33%`)**, **`0` NOT**, trading higher gate/AND count (`8,166` ANDs vs `3,072`) to attain the exact nibble-factored Kraft lower bound `GD = 7/round` via 3-cubic-coset 15-mask S-box fusion.
- **Complete 4-Point `PHOTON-256^-1` Inverse Permutation Frontier:** **`29,860`g** (`3,072`A, `GD = 192`, `AD = 24`), **`36,528`g** (`3,072`A, `GD = 109`, `AD = 24`), **`41,136`g** (`5,376`A, `GD = 97`, `AD = 24`), and **`57,680`g** (`10,920`A, `GD = 86`, `AD = 24`).
- **Standalone MDS Linear & Fused 15-Mask S-Box Subcircuits:** `32x32` `MixColumnSerial` (`M^8`: **`194` XOR @ `GD = 9`** and depth-optimal **`220` XOR @ `GD = 5`** vs `475` naive XORs), `InvMixColumnSerial` (`M^-8`: **`199` XOR @ `GD = 10`** and depth-optimal **`233` XOR @ `GD = 5`** vs `555` naive XORs), and fused 15-mask PRESENT S-box (`43g`, `11A`, `GD = 4`, `AD = 2`) & InvS-box (`51g`, `15A`, `GD = 4`, `AD = 2`).

## Complete Verified Circuit Tables (`0` NOT, `0` dead gates)

All metrics below are generated programmatically from `circuits/index.json`:

### 1. Full 12-Round `PHOTON-256` Forward Permutation (`256 -> 256` bits)

| Circuit | Total Gates (vs Mandal) | **AND** | XOR | XNOR | NOT | **GD** (vs Mandal) | **AD** (vs Mandal) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Mandal UNB NIST-LWC (`photon_perm_circ.txt`) | `43,706` (baseline) | `3,072` | `35,136` | `0` | `5,498` | `233` (baseline) | `36` (baseline) |
| **Min-Gate / Min-AND** (`photon256_min_gate`) | **`29,376`** (-14,330 / -32.79%) | **`3,072`** | `23,007` | `3,297` | **`0`** | **`170`** (-27.04%) | **`24`** (-33.33%) |
| **Min-AND Low-GD** (`photon256_min_and_gd108`) | **`35,067`** (-8,639 / -19.77%) | **`3,072`** | `30,283` | `1,712` | **`0`** | **`108`** (-53.65%) | **`24`** (-33.33%) |
| **Balanced Low-GD** (`photon256_gd96`) | **`36,802`** (-6,904 / -15.80%) | **`4,619`** | `29,682` | `2,501` | **`0`** | **`96`** (-58.80%) | **`24`** (-33.33%) |
| **Nibble-Factored Min-GD** (`photon256_min_gd`) | **`52,249`** (+8,543 / +19.55%) | **`8,166`** | `35,739` | `8,344` | **`0`** | **`84`** (-63.95%) | **`24`** (-33.33%) |

### 2. Full 12-Round `PHOTON-256^-1` Inverse Permutation (`256 -> 256` bits)

| Circuit | Total Gates | **AND** | XOR | XNOR | NOT | **GD** | **AD** |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Inv Min-Gate / Min-AND** (`photon256_inv_min_gate`) | **`29,860`** | **`3,072`** | `22,530` | `4,258` | **`0`** | **`192`** | **`24`** |
| **Inv Min-AND Low-GD** (`photon256_inv_min_and_gd109`) | **`36,528`** | **`3,072`** | `29,058` | `4,398` | **`0`** | **`109`** | **`24`** |
| **Inv Balanced Low-GD** (`photon256_inv_gd97`) | **`41,136`** | **`5,376`** | `31,266` | `4,494` | **`0`** | **`97`** | **`24`** |
| **Inv Nibble-Factored Min-GD** (`photon256_inv_min_gd`) | **`57,680`** | **`10,920`** | `35,001` | `11,759` | **`0`** | **`86`** | **`24`** |

### 3. Standalone MDS Linear Layers (`M^8`, `M^-8`) & Fused 15-Mask PRESENT S-Boxes

| Circuit | I/O Bits | Total Gates | AND | XOR | XNOR | NOT | **GD** | **AD** | Verification |
| :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **MixColumnSerial (M^8) Min-Gate** (`photon256_mc_min_gate`) | `32 -> 32` | **`194`** | `0` | `194` | `0` | `0` | **`9`** | `0` | Exact 32-basis proof (all 2^32 inputs) |
| **MixColumnSerial (M^8) Min-GD** (`photon256_mc_min_gd`) | `32 -> 32` | **`220`** | `0` | `220` | `0` | `0` | **`5`** | `0` | Exact 32-basis proof; proven min GD=5 |
| **InvMixColumnSerial (M^-8) Min-Gate** (`photon256_invmc_min_gate`) | `32 -> 32` | **`199`** | `0` | `199` | `0` | `0` | **`10`** | `0` | Exact 32-basis proof (all 2^32 inputs) |
| **InvMixColumnSerial (M^-8) Min-GD** (`photon256_invmc_min_gd`) | `32 -> 32` | **`233`** | `0` | `233` | `0` | `0` | **`5`** | `0` | Exact 32-basis proof; proven min GD=5 |
| **15-Mask PRESENT S-Box** (`photon256_sbox_15mask_gd4`) | `4 -> 15` | **`43`** | `11` | `20` | `12` | `0` | **`4`** | `2` | Exhaustive 16/16 truth-table proof |
| **15-Mask PRESENT InvS-Box** (`photon256_invsbox_15mask_gd4`) | `4 -> 15` | **`51`** | `15` | `19` | `17` | `0` | **`4`** | `2` | Exhaustive 16/16 truth-table proof |

## Algebraic Constructions & Exact Bounds

1. **Round-Structured `AD >= 24` and `AND >= 3,072` Lower Bounds & Simultaneous Attainment:**
   Each 4-bit PRESENT S-box (`S` and `S^-1`) has coordinate algebraic degrees `[2, 3, 3, 3]`, requiring `AD >= ceil(log2(3)) = 2` and multiplicative complexity `MC(S) = MC(S^-1) = 4` (Courtois et al. 2011; Stoffelen FSE 2016). Across `12` rounds and `64` parallel nibbles per round (`768` S-boxes), any round-structured circuit evaluating S-boxes per round requires `AD >= 12 * 2 = 24` and `>= 768 * 4 = 3,072` AND gates. Both `photon256_min_gate` and `photon256_min_and_gd108` (and their inverses) attain both round-structured bounds simultaneously (`AD = 24`, `3,072` ANDs) vs Mandal's `AD = 36` (`3/round`).
2. **Zero-Gate `AddConstant` Polarity Folding (`0` NOT, `0` Constant-1 Wire):**
   In forward rounds `1..11`, all `AddConstant` bits on column 0 fold into output `XOR <-> XNOR` flips on the preceding `MixColumnSerial` layer at zero extra gates and zero extra depth. In round 0, column-0 nibble constants `RC[i][0] in {0, 1, 2, 6, 9, 13, 14, 15}` are absorbed directly into polarity-folded S-box templates. In `PHOTON-256^-1`, all 12 `AddConstant` layers immediately follow `InvSubCells` and fold into `S^-1` output `XOR <-> XNOR` flips.
3. **Quadratic-Cancellation Arrival Skew (`y1 ^ y3` in `S`, `y1 ^ y2` in `S^-1`) + Kraft-Guarded `M^8` / `M^-8`:**
   Because coordinates `y1` and `y3` of PRESENT `S` share the identical cubic term `x0*(x1*x2 ^ x1*x3 ^ x2*x3)`, their sum `q = y1 ^ y3` has algebraic degree 2 (`AD = 1`, arriving at `GD = 4` in the 4-AND `GD = 5` S-box and at `GD = 3` in the `GD = 4` S-box; similarly `y0` arrives at `GD = 3`). Feeding the 5-bit bundle `(y0, y1, y2, y3, q)` per nibble (`40` inputs per column) into Kraft-guarded `M^8` brings every row's Kraft sum within budget `2^4 = 16`, reducing the MDS depth increment from `+5` to **`+4` per round**:
   - `12 * (5 + 4) = 108` (`photon256_min_and_gd108`) at exact `3,072` ANDs (`AD = 24`);
   - `12 * (4 + 4) = 96` (`photon256_gd96`) at `4,619` ANDs (`AD = 24`).
   Dually, `y1 ^ y2` in `S^-1` is quadratic, yielding `GD = 5 + 11 * 9 + 5 = 109` (`photon256_inv_min_and_gd109`, exact `3,072` ANDs) and `GD = 5 + 11 * 8 + 4 = 97` (`photon256_inv_gd97`).
4. **Three-Cubic-Coset 15-Mask Fusion & Exact Nibble-Factored Kraft-Optimal `GD = 84` (`12 * 7`):**
   Across all 15 non-zero linear masks `<m, S(x)>` (`m = 1..15`), there are only **3 distinct nonzero cubic parts** (verified programmatically in `verify_photon256_circuits.py`), allowing all 15 masks to be realized simultaneously at `GD = 4, AD = 2` in **`43` gates (`11` AND, `0` NOT)** (and `51` gates / `15` AND for `S^-1`). Exhaustive BFS over 2-input `{AND, XOR, XNOR}` proves that for `S`, masks `{1, 10, 11, 15}` are reachable at `GD <= 3` while the remaining 11 masks strictly require `GD >= 4` (for `S^-1`, `{1, 6, 7}` at `GD <= 3` and all 12 cubic masks strictly `GD >= 4`). Because `M^8` and `M^-8` are `8x8` MDS matrices over `GF(2^4)` where every row depends on all 8 nibbles and multiple rows hit `8` masks of depth `>= 4`, the maximum per-row nibble-factored Kraft sum is `8 * 2^4 = 128`, giving the exact nibble-factored round lower bound `ceil(log2(128)) = 7`. Composing per-nibble pruned 15-mask S-boxes (`GD <= 4`) with depth-3 (`ceil(log2(8)) = 3`) MDS binary XOR trees attains **`GD = 12 * 7 = 84`** (`photon256_min_gd`) and **`GD = 5 + 11 * 7 + 4 = 86`** (`photon256_inv_min_gd`).
5. **Standalone `M^8` / `M^-8` Linear Synthesis & Scope Note:**
   The 32 rows of `M^8` over `F_2` have Hamming weights `11..22` (sum of `wt(row) - 1` = `475` naive XORs; `min_GD = ceil(log2(22)) = 5`), and `M^-8` has weights `12..25` (`555` naive XORs; `min_GD = ceil(log2(25)) = 5`). Two-sided sparse reduction + randomized Paar + ping-pong transposition squeezing compresses `M^8` to `194` XORs (`GD = 9`) and `M^-8` to `199` XORs (`GD = 10`), while Kraft-guarded Paar achieves the proven minimum depth `GD = 5` in `220` and `233` XORs respectively.

## Prior-Art Context & Optimality Scope

- **Published Full-Permutation Boolean Circuit Baseline:** Kalikinkar Mandal's UNB NIST-LWC repository (`photon_perm_circ.txt`, `43,706` gates, `3,072` AND, `35,136` XOR, `5,498` INV, `GD = 233`, `AD = 36`) is the direct published Boolean netlist baseline for `PHOTON-256`. Neither `usnistgov/Circuits` (checked `data/slp/` and `2021-linearmaps/`) nor `Bristol Fashion` (`nigelsmart.github.io/MPC-Circuits`) publishes `PHOTON-256` circuits.
- **Related MPC / Garbled-Circuit / Linear-Layer Work:** Abidin, Pohle, & Preneel (ESORICS 2023 / ePrint 2023/1426) study arithmetic-circuit MPC encodings of PHOTON S-boxes, and Pohle, Abidin, & Preneel (arXiv:2405.20713) study projection-gate garbled circuits (different gate models, not directly comparable to 2-input Boolean SLPs). Xiang et al. (ToSC 2020) and follow-up linear-layer optimizers target standalone binary matrices.
- **Optimality Scope:** Proven optimality claims in this release are strictly scoped to: (i) `GD = 5` depth optimality for standalone `M^8` and `M^-8`; (ii) round-structured `AD = 24` and `3,072`-AND bounds for 12-round `PHOTON-256` / `PHOTON-256^-1`; and (iii) the nibble-factored Kraft bound `GD = 84` (`7/round`) for `PHOTON-256`. No claim of global unconstrained gate-count optimality is made for any circuit or for standalone `M^8` / `M^-8` XOR count.

## Bit-Order & State Convention

- **256-bit state (`x1..x256 -> y1..y256`):** Byte-oriented LSB-first (`bit 8*i + b` is bit `b` of state byte `i`, matching the NIST LWC `PHOTON-Beetle` byte array and Mandal's `photon_perm_circ.txt`). Within byte `i`, bits `0..3` hold nibble `2*i` (`st[(2*i)//8][(2*i)%8]`) and bits `4..7` hold nibble `2*i + 1`.
- **32-bit column (`x1..x32 -> y1..y32`):** Nibble `k` (`k = 0..7`) occupies bits `4*k .. 4*k+3` (LSB-first in `GF(2^4)/(x^4 + x + 1)`).
- **15-mask S-box (`x1..x4 -> y1..y15`):** Input nibble `x = (x1, x2, x3, x4)` LSB-first; output `y_m` (`m = 1..15`) is the parity `<m, S(x)>` (or `<m, S^-1(x)>`).

## Verification & Reproducibility

```bash
sha256sum -c SHA256SUMS
python3 verify_photon256_circuits.py
```

`verify_photon256_circuits.py` is zero-dependency Python 3 and verifies all 14 circuits on: SHA-256 integrity, strict `{AND, XOR, XNOR}` syntax (`0` NOT, `0` dead gates), exact gate/depth/AD counts against `circuits/index.json`, all 6 official NIST LWC `PHOTON-Beetle-Hash` KATs evaluated directly through every forward SLP circuit, the exact Mandal `0^256` state vector, 256 deterministic PRNG random vectors, exact `PHOTON-256^-1(PHOTON-256(x)) == x` round-trip invertibility, exhaustive `16/16` and `32`-basis proofs, exhaustive BFS verification of the nibble-factored Kraft bound, and mandatory last-gate mutation controls on all 14 circuits.

## References

- **J. Guo, T. Peyrin, & A. Poschmann** (2011), *The PHOTON Family of Lightweight Hash Functions*, CRYPTO 2011, LNCS 6841, pp. 222–239.
- **Z. Bao, A. Chakraborti, N. Datta, J. Guo, M. Nandi, T. Peyrin, & K. Yasuda** (2019–2023), *PHOTON-Beetle Authenticated Encryption and Hash Family* (v1.0), NIST Lightweight Cryptography Finalist.
- **K. Mandal**, *Boolean Circuits for NIST Lightweight Cryptography Candidates* (`photon_perm_circ.txt`), University of New Brunswick (`cs.unb.ca/~kmandal/nistlwc/lwc_circuit.html`).
- **N. T. Courtois, D. Hulme, & T. Mourouzis** (2011), *Solving Circuit Optimisation Problems in Cryptography and Cryptanalysis*, IACR ePrint 2011/475; **K. Stoffelen** (2016), *Optimizing S-Box Implementations for Several Criteria Using SAT Solvers*, FSE 2016, LNCS 9783, pp. 140–160.
- **A. Abidin, E. Pohle, & B. Preneel** (2023), *Arithmetic Circuit Implementations of S-boxes for SKINNY and PHOTON in MPC*, ESORICS 2023 / IACR ePrint 2023/1426; **E. Pohle, A. Abidin, & B. Preneel** (2024), *Fast Evaluation of S-boxes with Garbled Circuits*, arXiv:2405.20713.
- **Z. Xiang, X. Zeng, D. Lin, Z. Bao, & S. Zhang** (2020), *Optimizing Implementations of Linear Layers*, IACR ToSC 2020(2), pp. 120–145.

## License

MIT License — see [LICENSE](LICENSE).
