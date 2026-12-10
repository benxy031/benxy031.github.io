---
layout: page
title: Gapcoin proof of work
description: "How a Gapcoin block proves work: the prime gap, its merit, the difficulty and the retarget"
category: gapcoin
tags: feature pow
---

<h3 class="ui teal header" id="overview">How to read this page</h3>

This page explains the proof of work in Gapcoin Core 2606. For the wider codebase, see the [Gapcoin project map](/project/).

Sections: [Block header](#header) · [Gap end points](#endpoints) · [Primality](#primality) · [Difficulty](#difficulty) · [Retarget](#retarget) · [Subsidy](#subsidy) · [Chain work](#chainwork) · [Validation](#validation) · [Built-in miner](#miner) · [Checker](#checker) · [Quirks](#quirks)

Every claim carries one of four labels:

- **exact** — read from the source and cited as `file:line`;
- **measured** — produced by running a node built from that source, or the [independent checker](#checker), against the live chain;
- **derived** — follows from exact or measured facts by the reasoning given, but was not run;
- **hypothesis** — a plausible explanation that was not tested.

The source is [PrimesClub/Gapcoin at commit 0378045](https://github.com/PrimesClub/Gapcoin/commit/0378045cb82a5e15be0664f3be5844f59cd40c79) ("Gapcoin 2606 Code.", 2026-06-17, signed off by Pttn). Paths are relative to `src/`; files outside it are marked "repository root". Measurements were made with a node built from commit 0378045 (consensus sources unmodified). Chain figures are a snapshot taken 2026-12-09 23:45:08 UTC at tip 2,580,577 unless stated otherwise. The node links system GMP 6.3.0 (Ubuntu `libgmp10 2:6.3.0+dfsg-5ubuntu2`, `libgmp.so.10.5.0`); this is also the version pinned in `depends/packages/gmp.mk:2` (repository root, exact).

The previous Gapcoin Core 0.16.3 source is [gapcoin-project/gapcoin-core](https://github.com/gapcoin-project/gapcoin-core), branch `gapcoin-core-extended`, commit `6828bdebf2f07367799e41b04e081de24e322057` (2021-06-01); its PoWCore submodule is `dd68fcebaa47a63bc17244a677d77f98439e8932` and its `gmp.mk` pins GMP 6.1.2.

Sieve measurements below were made by driving PoWCore's own `Sieve.cpp` with a small harness calling the unmodified sources; the harness is not published. Code excerpts are verbatim except tabs are shown as four spaces. PoWCore paths are cited without the `PoWCore/` prefix; lower-case `pow.cpp` means `src/pow.cpp`.

This page is not an official document of the Gapcoin developers. Where it and the code disagree, the code is right.

<h3 class="ui teal header" id="header">Block header</h3>

**Exact.** `primitives/block.h:32-40` defines the header fields. The serialized hash in `primitives/block.cpp:15-18` commits to version, previous-block hash, merkle root, time, `nBits` and nonce: 84 bytes total. `nShift` and `nAdd` are not included in that hash; they are proof parameters applied to it.

<h3 class="ui teal header" id="endpoints">Gap end points</h3>

**Exact.** `PoW.cpp:58-92` checks shift ≥ 14 and ≤ 1024, requires the hash to occupy 256 bits and the adder to fit under 2^shift, then forms `start = hash · 2^shift + adder`. It requires `start` to pass GMP's probable-prime test and obtains `end` with `mpz_nextprime`. `PoW.h:17-18` calls the maximum-shift guard a compile-time "opt-out"; the guard is active at 1024.

The gap is the distance from this start prime to the next prime. `PoW.h:30-41` exposes the merit, difficulty, gap and validity check; validity means computed difficulty ≥ target difficulty.

<h3 class="ui teal header" id="primality">Primality</h3>

**Exact.** Endpoint verification uses `mpz_probab_prime_p(start, 25)` followed by `mpz_nextprime` (`PoW.cpp:82-89`). GMP 6.3.0 runs BPSW for this API; at 25 repetitions it adds one Miller–Rabin round. These checks are probable-prime tests, not a proof of primality. The independent checker uses GMP when available; its pure-Python engine uses Baillie–PSW.

**Exact.** PoWCore's sieve uses a base-2 Fermat test as a discovery filter (`Sieve.cpp:275-282`). That quick filter does not replace endpoint verification.

<h3 class="ui teal header" id="difficulty">Merit and difficulty</h3>

**Exact.** The merit is `gap length / ln(start)` in units of 2^48 (`PoWUtils.cpp:66-96`). The implementation calculates with fixed-point GMP integers and retains the low 64 bits. The tie-break value is derived from a double SHA-256 of the little-endian start and end encodings; it XORs the four 64-bit words (`PoWUtils.cpp:107-132`).

**Exact.** Difficulty is merit plus a pseudorandom offset modulo the fixed-point equivalent of `2 / ln(start)` (`PoWUtils.cpp:172-201`). The target gap estimate is `difficulty · ln(start)` (`PoWUtils.cpp:221-248`). A displayed difficulty divides the integer value by 2^48.

**Measured.** In a sample of 11,915 headers, all 5,724 blocks whose merit is below `nBits` nevertheless pass because of the tie-break term. Each has a gap exactly equal to the even `min_len = target_size & ~1`; the other 6,191 have a gap greater than `min_len`. Example: height 390 has gap and target size 3,624; height 0 has gap 3,908 and target size 3,059.

| sample class | count | observed gap |
|---|---:|---|
| merit < nBits | 5,724 | gap = min_len |
| merit ≥ nBits | 6,191 | gap > min_len |
{: .ui .celled .compact .table}

<h3 class="ui teal header" id="retarget">Difficulty retarget</h3>

**Exact.** The chain retargets each block toward 150 seconds (`pow.cpp:25-51`). It measures the difference between the latest block time and the previous block's time, with a special case for the first available block. Raw timespans below one second are clamped to one (`pow.cpp:34-48`). The fixed-point update is approximately `d + ln(150 / actual_timespan) / 256` when blocks were faster than target, and `/64` when they were slower (`PoWUtils.cpp:265-331`), with a maximum change of one difficulty unit per block and a minimum mainnet difficulty of 16.

**Derived from a model.** Because a slow interval decreases difficulty four times faster than an equally sized fast interval increases it, the equilibrium mean interval is below 150 seconds. Under the model of exponentially distributed block times with mean `150 · e^(d-D0)`, balancing the expected log update gives 144.28 seconds. With symmetric 1/256 steps, the same model gives 267.16 seconds. Simulation produced means around 144 seconds. This offers a mathematical explanation for the chain's measured mean spacing of 140.5 seconds over the last 2,000 blocks and 148.4 seconds over the whole chain; it does not prove that the model captures all real-world mining effects.

**Measured.** For 5,213 consecutive block pairs checked, 18 blocks are more than 15 seconds older than their parent. The largest backward steps are 771 seconds at block 1,715,206 and 734 seconds at block 1,184,911. Among sampled retargets, 23 raw timespans were below one second and therefore became one second in the calculation.

**Hypothesis.** The 169.9-second mean spacing during heights 2M–2.2M may reflect a falling hash rate. The period alone does not establish that cause; retarget bias and timestamp behavior also affect the observed spacing.

**Exact.** Mainnet uses `nBitsMin = 16 · 2^48` and a 150-second spacing. Testnet configures a 300-second target and a `2^48` minimum, but `pow.cpp:51` always calls the retarget with `testnet=false`. As a result, every chain uses the mainnet floor and 150-second target; testnet spacing only affects its first blocks. The checker reproduces testnet's genesis-to-block-1 jump.

<h3 class="ui teal header" id="subsidy">Subsidy</h3>

**Exact.** The 2606 subsidy starts from `((nBits >> 27) * COIN) >> 21`, then halves every 420,000 blocks (`validation.cpp:1841-1852`). Fees are split: the miner may claim the subsidy plus half the fees. On mainnet, before height 2,688,000, the full fees remain claimable (`validation.cpp:2489-2495`).

**Measured.** At the snapshot tip, the subsidy is 0.36426457 GAP after six halvings; the next halving is at height 2,940,000.

**Exact.** 0.16.3 instead applied a quadratic subsidy ramp over the first 1,152 blocks (`validation.cpp:1149-1171`); the 2606 code no longer has that special case.

<h3 class="ui teal header" id="chainwork">Chain work</h3>

**Exact.** A block's work is computed as `e^d` (`chain.cpp:125-133`), where `d = nBits / 2^48`, then converted to a 256-bit integer and left-padded to 64 hexadecimal digits. Above approximately 256 · ln(2) = 177.4457, the work value needs more than 256 bits; the unsigned padding-length subtraction then underflows (derived), so this path is not a valid general-purpose large-difficulty conversion.

**Exact.** `getnetworkminingpower` reports chain work divided by elapsed time; its implementation subtracts cumulative chain work at the window endpoints and divides by the timestamp span (`rpc/mining.cpp:103-147`). Equivalently, it sums `e^d` across the window and divides by its duration. At the snapshot tip, `e^d / 150 = 8.88·10^7`; using the recent 140.5-second mean gives `9.48·10^7`.

<h3 class="ui teal header" id="validation">Block validation</h3>

**Exact.** The contextual header check compares the claimed `nBits` with the computed next difficulty and reports `bad-diffbits` on mismatch (`validation.cpp:3945-3948`). The proof check reports `short-gap` (`validation.cpp:3703-3710`). `AcceptBlockHeader` performs the contextual difficulty check before `CheckBlockHeader` verifies the proof (`validation.cpp:4082-4089`).

`CheckBlock` caches successful checks in `CBlock::fChecked` (`validation.cpp:3793-3803, 3853-3854`). `ProcessNewBlock` can skip proof verification for ancestors of the assume-valid block when the best header has enough chain work (`validation.cpp:4263-4279`); starting with `-assumevalid=0` disables that shortcut.

<h3 class="ui teal header" id="miner">Built-in miner</h3>

**Exact.** Defaults in `rpc/mining.cpp:302-307` are a 33,554,432-element sieve, 900,000 primes and shift 25. `Miner` prepares the block hash and calls `run_sieve`; `CheckWork` sends a found block to normal block processing (`rpc/mining.cpp:317-387`).

**Exact.** `Sieve.cpp:103-106, 131-176` rounds the target size down to even `min_len`. If a gap is accepted, the scanner advances by twice that length. If the processor says continue, and the same gap is longer than `2 · min_len`, the next pass can encounter and report the same gap again. The restart checks in `rpc/mining.cpp:406-412` occur only after `run_sieve` returns. This repeat condition was reproduced by the unmodified sieve harness using the record block at height 646,118: with `nBits` 20.95468, the 8,350 gap exceeds `2 · 4,172` and the sieve was still running after 10 seconds and 1,011 process calls; at difficulty 21, the target length becomes 4,180, so `2 · 4,180` exceeds the gap and it returned after one report.

The miner's `BlockProcessor::process` returns `!CheckWork` (`rpc/mining.cpp:345-349`), while `Sieve.cpp:169-174` stops when `process` returns true. The processor comment says true means continue (`PoWProcessor.h:13-14`), so the documented meaning is inverted relative to the sieve's use.

**Exact.** The sieve logs each loop iteration. Debug-log messages are rate-limited to 1 MiB per hour per source location, while console output is not. The 0.16.3 miner had an explicit stale-block check (`miner.cpp:570-574`); 2606 no longer has it.

<h3 class="ui teal header" id="checker">Independent checker</h3>

The [MIT-licensed Python checker](/tools/gapcoin_pow_check.py) and its [test vectors](/tools/gapcoin_pow_vectors.json) are published with the site. It checks raw headers, individual proofs, retargets and chains, and offers `selftest`. The default primality engine uses `gmpy2` if installed, otherwise pure Python BPSW. See the [retarget simulation](/tools/retarget_sim.py) and the checker's `--help` output for options.

**Measured.** The self-tests passed with both engines: 122 passed, 0 failed. For block 646,118, the checker agreed with the node on the hash, endpoints, gap of 8,350, merit 41.93878373153988 and difficulty 41.94224572192586.

**Measured.** Against 11,915 sampled headers, the checker reported 11,915 PoW checks, 5,213 previous-hash links and 4,201 retarget checks, with zero failures and no mismatches against the node's JSON. The sample included all 5,724 blocks whose merit was below `nBits`.

<h3 class="ui teal header" id="quirks">Quirks</h3>

- `pow.cpp:19-23` defines `ComputeMinWork`, but it is never called; `PoWUtils.cpp:362-375` similarly defines an unused maximum-difficulty-decrease helper.
- `kernel/chainparams.cpp:221` sets regtest's `fPowNoRetargeting = true`, but the retarget implementation never reads that field. Its only reader is `MineBlocksOnDemand()` (`kernel/chainparams.h:126`), so regtest retargets like main.
- `PoW.cpp:70-72` comments that the hash should be in `(2^255, 2^256)`, but the code only checks that its bit length is 256. A hash equal to `2^255` therefore passes this particular test.
- `PoW.h:17-18` calls the shift limit "opt-out", while `PoW.cpp:64-68` calls the active `MAX_SHIFT` check "opt-in".
- `primitives/block.cpp:23` and mining RPC output use `%08x` for 64-bit `nBits`; the format specifies only eight hex digits. `ToString` can therefore truncate the printed value.
- `validation.h:102` names the subsidy parameter `nDifficulty`, while the definition calls it `nBits`.
- `pow.cpp:42` contains the comment typo "avilable asume optimal timespan".
- `EnableFuzzDeterminism()` bypasses all proof checks when enabled (`pow.cpp:62-66`); this is a fuzz-testing path, not normal consensus validation.
