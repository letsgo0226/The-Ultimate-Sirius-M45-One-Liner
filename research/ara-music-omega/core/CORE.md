# ARA-MUSIC-Ω vΩ research baseline: the core

**Verified scope:** isolated POSIX shell + Python 3.12 (including the standard library).
The complete shell line including trailing LF is **1,620 bytes**. It contains no
score, soundbank, singer, plug-in, network request or shell launch based on input.
The host shell and Python interpreter, the canonicalizer, renderer, finite
optimizer, models, score and produced program are all **outside** that size.

## Algebra

For each length k let \(B_k=(256^k-1)/255\). For bytes ordered least-significant
first set \(x=\sum_{i=0}^{k-1}b_i256^i\), so \(s=1+B_k+x\). This equals the
specified recurrence \(G(b::T)=256(G(T)-1)+b+2\). For fixed k, x enumerates
[0, 256^k−1] exactly once, so \(s-1\) fills \([B_k,B_{k+1})\). Adjacent
intervals partition the nonnegative integers. The unique k followed by the
k-byte little-endian form of \(s-1-B_k\) defines D, proving both inverses.
In particular 1 encodes empty bytes, 2 encodes one NUL, and 258 encodes two.
These are byte strings, not guaranteed UTF-8: a lone 0xff is an immediate
counterexample.

Let \(\operatorname{Serialize}_{3.12}\) be the compact, sorted, UTF‑8 JSON
canonicalizer included here. It requires W's eight fields and rejects
duplicates or non-finite values. It is not a cross-language canonical standard,
does not Unicode-normalize lyrics and does not claim to validate every renderer
field. The raw core still accepts all finite byte strings as data.
For any finite accepted W, with adequate computational resources,
\(\operatorname{Parse}(\operatorname{Run}(Q_{G(\operatorname{Serialize}(W))}))=W\).
The two Quines expose explicit self-print modes; Q and each generated program
print their complete canonical shell source, not just an inner payload.
A generated program decodes data rather than evaluating the decoded work.

## Run

    python3 -B canonical_spec.py < score.json > work.canonical.json
    sh ARA-MUSIC-Omega.sh encode < work.canonical.json > work.code
    sh ARA-MUSIC-Omega.sh specialize < work.code > work.program.sh
    sh work.program.sh run | cmp work.canonical.json -
    sh work.program.sh quine | cmp work.program.sh -
    sh ARA-MUSIC-Omega.sh quine | cmp ARA-MUSIC-Omega.sh -

For arbitrary audio bytes, use the same encode/decode or pack/run commands
with the bytes as input. Use stdin for long numeric codes. Hex is a transport
notation, not a different encoding. Decimal CLI input follows Python's digit
limit. The generated program uses a here-document instead of passing a long
argument to Python. Actual execution still has finite RAM, implementation limits
and disk costs; there is no universal physical-resource guarantee.

## Lower bound, rendering and integrations

For any deterministic, fixed interpretation of byte programs plus fixed
side-information, fewer than 256^k programs have length below k. Consequently
at least one of the 256^k arbitrary k-byte outputs cannot be represented by a
program shorter than k bytes. A work-dependent model/asset counts as additional
information; it cannot be used for free in this argument. This counting bound
does not provide the minimum program length for a particular piece, nor does
it solve unrestricted Kolmogorov complexity. See the separate finite certificate
format for a different, explicit bounded optimization claim.

For score-to-sound, the accompaniment and source/filter voice depend on the
separate renderer, exact score, seed and pinned environment. This is not a
proof of artistic merit, natural diction across languages or bit-exact audio
re-rendering across arbitrary systems. Directly reconstructing the same
original WAV bytes is a different and much simpler guarantee.

The photonic baseline is an exact complex-rational digital analogue of
\(U=H\,\mathrm{diag}(1,z)\,H\), with \(z\in\{1,i,-1,-i\}\) and the normalized
two-mode Hadamard H. It compares an expanded matrix with a two-stage factorization
and checks norm conservation; it provides no hardware or speedup evidence.

ARA-Ω is used at the recurrence interface; GM-Ω is represented by self-source
witnesses; UHFPC is a conceptual relationship and not a convergence result.
No live ST-Ω, DARC-Net, GM-MV-Ω, Schumann-machine wiring, recursive autonomous
self-modification or production deployment is included. The isolated module
can be removed or reverted without modifying an existing research core.
