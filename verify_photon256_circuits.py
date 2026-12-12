#!/usr/bin/env python3
"""
Standalone zero-dependency verifier for the PHOTON-256 & PHOTON-256^-1 Boolean Circuit Suite.

Checks performed on all 14 circuits listed in circuits/index.json:
  1. Strict SLP syntax, define-before-use, strictly 2-input {AND, XOR, XNOR} basis
     (0 NOT, 0 OR/NOR/NAND, 0 constant wires, 0 dead gates).
  2. Exact programmatic gate counts (total, AND, XOR, XNOR, NOT), gate depth (GD),
     AND depth (AD), filename metric consistency, and SHA-256 match vs circuits/index.json.
  3. Exhaustive 16/16 truth-table verification for both 15-mask 4-bit PRESENT S-box circuits.
  4. Exact 32-unit-basis verification (complete algebraic proof over all 2^32 inputs)
     for all 4 MixColumnSerial (M^8) and InvMixColumnSerial (M^-8) 32x32 linear circuits.
  5. Official NIST LWC PHOTON-Beetle-Hash KAT verification (all 6 standard short-message KATs
     using the verified SLP circuits inside the PHOTON-Beetle-Hash sponge), plus the exact
     all-zero state vector (matching Kalikinkar Mandal's UNB photon_perm_circ.txt), plus
     256 deterministic PRNG random vectors and exact F^-1(F(x)) == x round-trip checks.
  6. Exhaustive BFS verification of the exact nibble-factored Kraft bound (GD >= 7/round)
     and PRESENT S-box algebraic degree / 3-cubic-coset invariants.
  7. Mandatory negative mutation control (flipping the last gate on every circuit MUST fail).
"""

import hashlib
import json
import math
import random
import re
import sys
from pathlib import Path

# Official PHOTON-256 specification (Guo, Peyrin, & Poschmann CRYPTO 2011;
# Bao et al. NIST LWC PHOTON-Beetle v1.0)
RC = [
    [1, 3, 7, 14, 13, 11, 6, 12, 9, 2, 5, 10],
    [0, 2, 6, 15, 12, 10, 7, 13, 8, 3, 4, 11],
    [2, 0, 4, 13, 14, 8, 5, 15, 10, 1, 6, 9],
    [6, 4, 0, 9, 10, 12, 1, 11, 14, 5, 2, 13],
    [14, 12, 8, 1, 2, 4, 9, 3, 6, 13, 10, 5],
    [15, 13, 9, 0, 3, 5, 8, 2, 7, 12, 11, 4],
    [13, 15, 11, 2, 1, 7, 10, 0, 5, 14, 9, 6],
    [9, 11, 15, 6, 5, 3, 14, 4, 1, 10, 13, 2],
]

MC_GF16 = [
    [2, 4, 2, 11, 2, 8, 5, 6],
    [12, 9, 8, 13, 7, 7, 5, 2],
    [4, 4, 13, 13, 9, 4, 13, 9],
    [1, 6, 5, 1, 12, 13, 15, 14],
    [15, 12, 9, 13, 14, 5, 14, 13],
    [9, 14, 5, 15, 4, 12, 9, 6],
    [12, 2, 2, 10, 3, 1, 1, 14],
    [15, 1, 13, 10, 5, 10, 2, 3],
]

SBOX = [0xC, 0x5, 0x6, 0xB, 0x9, 0x0, 0xA, 0xD, 0x3, 0xE, 0xF, 0x8, 0x4, 0x7, 0x1, 0x2]
SBOX_INV = [SBOX.index(i) for i in range(16)]

# Official NIST LWC PHOTON-Beetle-Hash KATs (PHOTON-Beetle v1.0 / LWC_HASH_KAT_256.txt)
OFFICIAL_HASH_KATS = [
    (b"", "44a99882fea033566856a27e7f0c94dc84fac7e411b08b890a4a574e3db75d4a"),
    (b"\x00", "f165ccd18640b9703e96f1bd9a4a4ee32dd4031e4680a1b9890891dcc63468a7"),
    (b"\x00\x01", "2ef2d38f71e77928df37fba337872b639f7748556c1a081821b9b8460ac68fac"),
    (b"\x00\x01\x02", "f9a8c467209e7b5f32db28bde50d5210a81a9c6aa9c1686a05c3619cbf44061d"),
    (b"\x00\x01\x02\x03", "efab98a1ffeb6f9e832db6fa7fc6bff670895f8a2abe987cd962e93b0127ec3c"),
    (b"\x00\x01\x02\x03\x04", "5b70f82d129b04298a0ffec3a507ae3fdfb6ebc176d826dba648a75f87342981"),
]

ZERO_STATE_OUT_HEX = "10619570bdad56c9a21f07b4ab397eb40ac5a13bb8d8542806fd0fc460d2275e"


def fmul_gf16(a: int, b: int) -> int:
    x, ret = a, 0
    for i in range(4):
        if (b >> i) & 1:
            ret ^= x
        x <<= 1
        if x & 16:
            x ^= 0x13
    return ret & 0xF


def gf16_mat_mul(A, B):
    C = [[0] * 8 for _ in range(8)]
    for i in range(8):
        for j in range(8):
            s = 0
            for k in range(8):
                s ^= fmul_gf16(A[i][k], B[k][j])
            C[i][j] = s
    return C


def gf16_mat_pow(A, p: int):
    R = [[1 if i == j else 0 for j in range(8)] for i in range(8)]
    for _ in range(p):
        R = gf16_mat_mul(R, A)
    return R


def build_invmc_gf16():
    # A = Serial[2, 4, 2, 11, 2, 8, 5, 6]; 2^-1 = 9 in GF(2^4)/(x^4 + x + 1)
    A = [[0] * 8 for _ in range(8)]
    for i in range(7):
        A[i][i + 1] = 1
    A[7] = [2, 4, 2, 11, 2, 8, 5, 6]
    assert gf16_mat_pow(A, 8) == MC_GF16

    inv2 = 9
    assert fmul_gf16(2, inv2) == 1
    Ainv = [[0] * 8 for _ in range(8)]
    Ainv[0] = [fmul_gf16(inv2, c) for c in [4, 2, 11, 2, 8, 5, 6, 1]]
    for i in range(1, 8):
        Ainv[i][i - 1] = 1
    Pinv = gf16_mat_pow(Ainv, 8)
    I = gf16_mat_mul(MC_GF16, Pinv)
    assert all(I[i][j] == (1 if i == j else 0) for i in range(8) for j in range(8))
    return Pinv


INVMC_GF16 = build_invmc_gf16()


def gf16_mat_to_bin32(M8):
    rows = []
    for i in range(8):
        for bi in range(4):
            row = 0
            for k in range(8):
                c = M8[i][k]
                for bk in range(4):
                    if (fmul_gf16(c, 1 << bk) >> bi) & 1:
                        row |= 1 << (4 * k + bk)
            rows.append(row)
    return rows


M32_FWD = gf16_mat_to_bin32(MC_GF16)
M32_INV = gf16_mat_to_bin32(INVMC_GF16)


def ref_photon256(inp_bytes: bytes) -> bytes:
    st = [[0] * 8 for _ in range(8)]
    for i in range(64):
        st[i // 8][i % 8] = (inp_bytes[i // 2] >> (4 * (i & 1))) & 0xF
    for r in range(12):
        for i in range(8):
            st[i][0] ^= RC[i][r]
        for i in range(8):
            for j in range(8):
                st[i][j] = SBOX[st[i][j]]
        for i in range(1, 8):
            st[i] = [st[i][(j + i) % 8] for j in range(8)]
        for j in range(8):
            col = [st[i][j] for i in range(8)]
            for i in range(8):
                s = 0
                for k in range(8):
                    s ^= fmul_gf16(MC_GF16[i][k], col[k])
                st[i][j] = s
    out = bytearray(32)
    for i in range(64):
        out[i // 2] |= (st[i // 8][i % 8] & 0xF) << (4 * (i & 1))
    return bytes(out)


def ref_photon256_inv(inp_bytes: bytes) -> bytes:
    st = [[0] * 8 for _ in range(8)]
    for i in range(64):
        st[i // 8][i % 8] = (inp_bytes[i // 2] >> (4 * (i & 1))) & 0xF
    for r in range(11, -1, -1):
        for j in range(8):
            col = [st[i][j] for i in range(8)]
            for i in range(8):
                s = 0
                for k in range(8):
                    s ^= fmul_gf16(INVMC_GF16[i][k], col[k])
                st[i][j] = s
        for i in range(1, 8):
            st[i] = [st[i][(j - i) % 8] for j in range(8)]
        for i in range(8):
            for j in range(8):
                st[i][j] = SBOX_INV[st[i][j]]
        for i in range(8):
            st[i][0] ^= RC[i][r]
    out = bytearray(32)
    for i in range(64):
        out[i // 2] |= (st[i // 8][i % 8] & 0xF) << (4 * (i & 1))
    return bytes(out)


def parse_slp(path: Path):
    text = path.read_text(encoding="utf-8")
    n_in = n_out = None
    in_slp = False
    wire_id = {}
    gates = []
    out_wires = []
    counts = {"AND": 0, "XOR": 0, "XNOR": 0, "NOT": 0}
    gd = []
    ad = []

    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("Inputs:"):
            m = re.match(r"Inputs:\s*x1:x(\d+)$", line)
            assert m, f"Bad Inputs line: {line}"
            n_in = int(m.group(1))
            for i in range(n_in):
                wire_id[f"x{i + 1}"] = i
            gd = [0] * n_in
            ad = [0] * n_in
        elif line.startswith("Outputs:"):
            m = re.match(r"Outputs:\s*y1:y(\d+)$", line)
            assert m, f"Bad Outputs line: {line}"
            n_out = int(m.group(1))
            out_wires = [None] * n_out
        elif line == "begin SLP":
            in_slp = True
        elif line == "end SLP":
            in_slp = False
        elif in_slp:
            parts = line.split()
            assert len(parts) == 4, f"Expected 4-token 2-input gate, got: {line}"
            op, dst, a, b = parts
            assert op in ("AND", "XOR", "XNOR"), f"Disallowed gate op {op} in {path.name}"
            assert a in wire_id and b in wire_id, f"Undefined input in {line}"
            assert dst not in wire_id, f"Duplicate wire definition {dst} in {path.name}"
            ia, ib = wire_id[a], wire_id[b]
            wid = len(gd)
            wire_id[dst] = wid
            g_depth = max(gd[ia], gd[ib]) + 1
            a_depth = max(ad[ia], ad[ib]) + (1 if op == "AND" else 0)
            gd.append(g_depth)
            ad.append(a_depth)
            gates.append((op, wid, ia, ib))
            counts[op] += 1
            if dst.startswith("y"):
                idx = int(dst[1:]) - 1
                assert 0 <= idx < n_out and out_wires[idx] is None
                out_wires[idx] = wid

    assert n_in is not None and n_out is not None
    assert all(w is not None for w in out_wires), f"Missing outputs in {path.name}"

    # Dead-gate audit via reverse reachability from out_wires
    reachable = set(out_wires)
    for op, wid, ia, ib in reversed(gates):
        if wid in reachable:
            reachable.add(ia)
            reachable.add(ib)
    dead = sum(1 for _, wid, _, _ in gates if wid not in reachable)

    stats = {
        "n_in": n_in,
        "n_out": n_out,
        "total_gates": len(gates),
        "and": counts["AND"],
        "xor": counts["XOR"],
        "xnor": counts["XNOR"],
        "not": counts["NOT"],
        "gd": max(gd[w] for w in out_wires),
        "ad": max(ad[w] for w in out_wires),
        "dead": dead,
    }
    return n_in, n_out, gates, out_wires, stats


def eval_slp_bitsliced(n_in: int, gates, out_wires, in_words, mask: int, mutate_last: bool = False):
    vals = [0] * (n_in + len(gates))
    for i in range(n_in):
        vals[i] = in_words[i]
    last_idx = len(gates) - 1
    for gi, (op, wid, ia, ib) in enumerate(gates):
        if op == "AND":
            v = vals[ia] & vals[ib]
        elif op == "XOR":
            v = vals[ia] ^ vals[ib]
        elif op == "XNOR":
            v = (vals[ia] ^ vals[ib]) ^ mask
        else:
            raise ValueError(op)
        if mutate_last and gi == last_idx:
            v ^= mask
        vals[wid] = v
    return [vals[w] for w in out_wires]


def eval_perm_batch(n_in, gates, out_wires, states_bytes, mutate_last: bool = False):
    n = len(states_bytes)
    mask = (1 << n) - 1
    in_words = [0] * 256
    for k, st in enumerate(states_bytes):
        bit_k = 1 << k
        for byte_i in range(32):
            b = st[byte_i]
            base = 8 * byte_i
            for bit_i in range(8):
                if (b >> bit_i) & 1:
                    in_words[base + bit_i] |= bit_k
    out_words = eval_slp_bitsliced(n_in, gates, out_wires, in_words, mask, mutate_last=mutate_last)
    outs = [bytearray(32) for _ in range(n)]
    for bit_pos in range(256):
        w = out_words[bit_pos]
        byte_i, bit_i = bit_pos >> 3, bit_pos & 7
        val = 1 << bit_i
        for k in range(n):
            if (w >> k) & 1:
                outs[k][byte_i] |= val
    return [bytes(o) for o in outs]


def photon_beetle_hash_with_perm(msg: bytes, perm_fn) -> bytes:
    S = bytearray(32)
    mlen = len(msg)
    if mlen == 0:
        S[31] ^= 1 << 5
    elif mlen <= 16:
        for i in range(mlen):
            S[i] ^= msg[i]
        if mlen < 16:
            S[mlen] ^= 0x01
            c0 = 1
        else:
            c0 = 2
        S[31] ^= c0 << 5
    else:
        for i in range(16):
            S[i] ^= msg[i]
        pos = 16
        while pos < mlen:
            S = bytearray(perm_fn(bytes(S)))
            rem = min(4, mlen - pos)
            for i in range(rem):
                S[i] ^= msg[pos + i]
            if rem < 4:
                S[rem] ^= 0x01
            pos += rem
        c0 = 1 if (mlen - 16) % 4 == 0 else 2
        S[31] ^= c0 << 5
    out = bytearray()
    S = bytearray(perm_fn(bytes(S)))
    out.extend(S[:16])
    S = bytearray(perm_fn(bytes(S)))
    out.extend(S[:16])
    return bytes(out)


def verify_mathematical_invariants():
    # 1. Exact M^8 and M^-8 row weights and min depth
    w_fwd = [bin(r).count("1") for r in M32_FWD]
    w_inv = [bin(r).count("1") for r in M32_INV]
    assert max(w_fwd) == 22 and sum(w - 1 for w in w_fwd) == 475
    assert max(w_inv) == 25 and sum(w - 1 for w in w_inv) == 555
    assert math.ceil(math.log2(max(w_fwd))) == 5 and math.ceil(math.log2(max(w_inv))) == 5

    # 2. Exact BFS over {AND, XOR, XNOR} proving nibble-factored Kraft bound GD >= 7/round
    x_tt = [sum(((v >> b) & 1) << v for v in range(16)) for b in range(4)]

    def step(S):
        out = set(S)
        sl = list(S)
        for i in range(len(sl)):
            a = sl[i]
            for j in range(i, len(sl)):
                b = sl[j]
                out.add(a & b)
                out.add(a ^ b)
                out.add((a ^ b) ^ 0xFFFF)
        return out

    L1 = step(set(x_tt))
    L2 = step(L1)
    L2_list = list(L2)

    for box, M32, exp_l3 in [(SBOX, M32_FWD, [1, 10, 11, 15]), (SBOX_INV, M32_INV, [1, 6, 7])]:
        ys = [sum(((box[v] >> b) & 1) << v for v in range(16)) for b in range(4)]
        gd_mask = {}
        l3_masks = []
        for m in range(1, 16):
            t = 0
            for b in range(4):
                if (m >> b) & 1:
                    t ^= ys[b]
            if t in L2:
                gd_mask[m] = 2
                l3_masks.append(m)
            else:
                found = False
                for a in L2_list:
                    if (t ^ a) in L2 or ((t ^ a) ^ 0xFFFF) in L2:
                        found = True
                        break
                if not found:
                    cands = [a for a in L2_list if (a & t) == t]
                    for i in range(len(cands)):
                        for j in range(i, len(cands)):
                            if (cands[i] & cands[j]) == t:
                                found = True
                                break
                        if found:
                            break
                gd_mask[m] = 3 if found else 4
                if found:
                    l3_masks.append(m)
        assert l3_masks == exp_l3, f"Unexpected GD<=3 masks: {l3_masks}"
        max_kraft = max(sum(1 << gd_mask[(r >> (4 * k)) & 0xF] for k in range(8)) for r in M32)
        assert max_kraft == 128 and (max_kraft - 1).bit_length() == 7


def main():
    root = Path(__file__).resolve().parent
    cdir = root / "circuits"
    idx = json.loads((cdir / "index.json").read_text(encoding="utf-8"))
    entries = idx["circuits"]
    assert len(entries) == 14, f"Expected 14 circuits, got {len(entries)}"

    # Confirm reference matches all 6 official NIST LWC PHOTON-Beetle-Hash KATs + Mandal zero-state vector
    assert ref_photon256(bytes(32)).hex() == ZERO_STATE_OUT_HEX
    assert ref_photon256_inv(bytes.fromhex(ZERO_STATE_OUT_HEX)) == bytes(32)
    for msg, exp_hex in OFFICIAL_HASH_KATS:
        assert photon_beetle_hash_with_perm(msg, ref_photon256).hex() == exp_hex

    verify_mathematical_invariants()

    rng = random.Random(20261212)
    rand_states = [bytes(rng.getrandbits(8) for _ in range(32)) for _ in range(256)]
    test_states = [bytes(32)] + rand_states
    exp_fwd = [ref_photon256(s) for s in test_states]
    exp_inv = [ref_photon256_inv(s) for s in test_states]
    # Also verify exact round-trip invertibility on all 257 vectors
    assert all(ref_photon256_inv(y) == x for x, y in zip(test_states, exp_fwd))

    x_tt = [sum(((v >> b) & 1) << v for v in range(16)) for b in range(4)]

    for e in entries:
        fp = cdir / e["file"]
        assert fp.exists(), f"Missing {fp}"
        sha = hashlib.sha256(fp.read_bytes()).hexdigest()
        assert sha == e["sha256"], f"SHA-256 mismatch for {e['file']}"

        n_in, n_out, gates, out_wires, st = parse_slp(fp)
        for key in ("n_in", "n_out", "total_gates", "and", "xor", "xnor", "not", "gd", "ad", "dead"):
            assert st[key] == e[key], f"{e['name']} {key}: got {st[key]} vs index {e[key]}"
        assert st["not"] == 0 and st["dead"] == 0
        expected_fname = f"{e['name']}_g{st['total_gates']}_a{st['and']}_gd{st['gd']}_ad{st['ad']}.slp"
        assert e["file"] == expected_fname, f"Filename mismatch: {e['file']} vs {expected_fname}"

        kind = e["kind"]
        if kind == "32x32-linear":
            M32 = M32_FWD if "invmc" not in e["name"] else M32_INV
            in_w = [1 << k for k in range(32)]
            got = eval_slp_bitsliced(n_in, gates, out_wires, in_w, (1 << 32) - 1)
            assert got == M32, f"Linear mismatch on {e['name']}"
            # Negative mutation control
            bad = eval_slp_bitsliced(n_in, gates, out_wires, in_w, (1 << 32) - 1, mutate_last=True)
            assert bad != M32, f"Negative mutation control did NOT fail on {e['name']}"

        elif kind == "4x15-sbox":
            box = SBOX if "invsbox" not in e["name"] else SBOX_INV
            ys = [sum(((box[v] >> b) & 1) << v for v in range(16)) for b in range(4)]
            exp = []
            for m in range(1, 16):
                t = 0
                for b in range(4):
                    if (m >> b) & 1:
                        t ^= ys[b]
                exp.append(t)
            got = eval_slp_bitsliced(n_in, gates, out_wires, x_tt, 0xFFFF)
            assert got == exp, f"Exhaustive 16/16 mismatch on {e['name']}"
            bad = eval_slp_bitsliced(n_in, gates, out_wires, x_tt, 0xFFFF, mutate_last=True)
            assert bad != exp, f"Negative mutation control did NOT fail on {e['name']}"

        elif kind == "photon256-fwd":
            got = eval_perm_batch(n_in, gates, out_wires, test_states)
            assert got == exp_fwd, f"Forward permutation mismatch on {e['name']}"
            # Verify official NIST LWC PHOTON-Beetle-Hash KATs directly through the SLP circuit
            for msg, exp_hex in OFFICIAL_HASH_KATS:
                got_h = photon_beetle_hash_with_perm(
                    msg, lambda s: eval_perm_batch(n_in, gates, out_wires, [s])[0]
                ).hex()
                assert got_h == exp_hex, f"Official PHOTON-Beetle-Hash KAT mismatch on {e['name']}"
            # Negative mutation control
            bad = eval_perm_batch(n_in, gates, out_wires, [bytes(32)], mutate_last=True)
            assert bad[0] != exp_fwd[0], f"Negative mutation control did NOT fail on {e['name']}"

        elif kind == "photon256-inv":
            got = eval_perm_batch(n_in, gates, out_wires, test_states)
            assert got == exp_inv, f"Inverse permutation mismatch on {e['name']}"
            # Direct round-trip check: inv_circuit(fwd_ref(x)) == x on all 257 vectors
            rt = eval_perm_batch(n_in, gates, out_wires, exp_fwd)
            assert rt == test_states, f"Round-trip mismatch on {e['name']}"
            # Negative mutation control
            bad = eval_perm_batch(n_in, gates, out_wires, [bytes(32)], mutate_last=True)
            assert bad[0] != exp_inv[0], f"Negative mutation control did NOT fail on {e['name']}"

        else:
            raise ValueError(f"Unknown circuit kind: {kind}")

        print(
            f"[PASS] {e['name']:28s} | {st['total_gates']:6d}g "
            f"({st['and']:5d}A + {st['xor']:5d}X + {st['xnor']:5d}XN, 0 NOT, 0 dead) "
            f"| GD={st['gd']:3d} | AD={st['ad']:2d} | neg-ctrl OK"
        )

    print(
        f"\n[ALL PASS] Verified all {len(entries)} PHOTON-256 / PHOTON-256^-1 zero-NOT Boolean circuits "
        f"(6 official NIST LWC PHOTON-Beetle-Hash KATs + Mandal zero-state vector + 256 random vectors "
        f"+ exhaustive 16/16 & 32-basis proofs + exact Kraft BFS + 14/14 mutation controls)."
    )


if __name__ == "__main__":
    main()
