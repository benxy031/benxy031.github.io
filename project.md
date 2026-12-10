---
layout: page
title: Gapcoin project map
description: What Gapcoin Core 2606 is made of, which rules it enforces, and what changes at height 2,688,000
category: gapcoin
tags: feature project
---

<h3 class="ui teal header" id="how-to-read">How to read this page</h3>

This page maps the current Gapcoin node, Gapcoin Core 2606: where its code comes from, what it builds, which rules it enforces, what changed since 0.16.3 and what changes at block 2,688,000. The proof of work has its own page, [Gapcoin proof of work](/pow/).

Sections: [Lineage](#lineage) · [Components](#components) · [Chains](#chains) · [Consensus rules](#consensus) · [Changes since 0.16.3](#changes) · [Height 2,688,000](#height-2688000) · [Addresses and keys](#addresses) · [Network snapshot](#snapshot) · [Quirks](#quirks) · [Riecoin traces](#traces)

Every claim carries one of four labels:

- **exact** — read from the source and cited as `file:line`;
- **measured** — produced by running a node built from that source, or the [independent checker](/pow/#checker), against the live chain;
- **derived** — follows from exact or measured facts by the reasoning given, but was not run;
- **hypothesis** — a plausible explanation that was not tested.

The source is [PrimesClub/Gapcoin at commit 0378045](https://github.com/PrimesClub/Gapcoin/commit/0378045cb82a5e15be0664f3be5844f59cd40c79) ("Gapcoin 2606 Code.", 2026-06-17, signed off by Pttn). Paths are relative to `src/`; files outside it are marked "repository root". Measurements were made with a node built from commit 0378045 (consensus sources unmodified). Chain figures are a snapshot taken 2026-12-09 23:45:08 UTC at tip 2,580,577 unless stated otherwise.

This page is not an official document of the Gapcoin developers. Where it and the code disagree, the code is right.

<h3 class="ui teal header" id="lineage">Lineage</h3>

Three client generations have run the same network:

| client | source | based on | status |
|---|---|---|---|
| Gapcoin 0.9.2 | [gapcoin-project/gapcoin](https://github.com/gapcoin-project/gapcoin), tag `v0.9.2-rev2` (commit `9a2991f83c60`, 2015-01-09) | a Bitcoin 0.9-era codebase | the original client line; protocol version 70002; GitHub release published 2021-04-18 |
| Gapcoin 0.16.3 | [gapcoin-project/gapcoin-core](https://github.com/gapcoin-project/gapcoin-core) | Bitcoin Core 0.16.3 | released 2021-04-20 ("Upgrade of 0.9.2 to 0.16.3"), then 0.16.3.X (2021-05-11), 0.16.3.1 "minimal version" and 0.16.3.1.X "extended version" (2021-05-24) |
| Gapcoin Core 2606 | [PrimesClub/Gapcoin](https://github.com/PrimesClub/Gapcoin) | Riecoin Core 2606 | current; a development build (see below) |
{: .ui .celled .compact .table}

The repository `README.md` (repository root, line 5, exact) describes the current code as:

> This repository hosts the Gapcoin Core source code, directly based on [Riecoin Core](https://riecoin.xyz/Core/). Gapcoin is a Bitcoin like peer-to-peer currency but with useful Proof of Work, using Prime Gaps instead of hashes for its PoW.

**Where it sits in the Bitcoin Core history** (measured with `git`): the ancestor commit `48b952cbb67e` ("build: bump to 31.99", 2026-03-06) is 1,162 commits behind the Gapcoin commit, and 72 of those 1,162 are authored by Pttn, the oldest with author date 2024-04-02, which is earlier than the ancestor itself. So Gapcoin Core 2606 is Riecoin Core 2606 on the Bitcoin Core master 31.99 development line, with upstream merges up to 2026-06-04, and the Riecoin patch series was carried forward by rebase (derived).

**A development build.** The repository-root `CMakeLists.txt:30-35` sets the client name "Gapcoin Core", `CLIENT_VERSION_MONTH 2606`, revision 0, release candidate 0, `CLIENT_VERSION_IS_RELEASE "false"` and copyright year 2026 (exact). Because it is not a release, the node shows a pre-release warning that this is a development version and that news is posted on Gapcoin.club (`node/warnings.cpp:22-27`, exact). It reports subversion `/Dev:2606/` and protocol version 260600 (measured, `getnetworkinfo`; `node/protocol_version.h:14` sets `PROTOCOL_VERSION = CLIENT_VERSION`). The minimum peer protocol version is 70002 (`node/protocol_version.h:20`, exact), so 0.16.3 peers (70015) are accepted (derived); 0.9.2 (70002) is exactly at the minimum (not tested).

**One network.** The P2P magic bytes `d1 df e6 f9`, P2P port 31469 and the genesis block are identical in 0.16.3 and 2606 (exact, both sources), so old and new nodes share one P2P network. Genesis (`kernel/chainparams.cpp:105-108`, exact): coinbase text "The Times 15/Oct/2014 US data sends global stocks into tail-spin", time 1413914400 (2014-10-21 18:00:00 UTC), nonce 13370, difficulty 16, version 1, shift 20, adder 1023209 (bytes `e9 9c 0f`), block hash `e798f3ae4f57adcf25740fe43100d95ec4fd5d43a1568bc89e2b25df89ff6cb0`, merkle root `261010cfad2ae26a355e56c2551ea2cc05549df11db7f40db7c2b9e3b40e1194`. Its proof of work is checked step by step on the [proof-of-work page](/pow/#checker).

<h3 class="ui teal header" id="components">Components</h3>

**Binaries.** Which programs a build produces is decided by options in the repository-root `CMakeLists.txt` (table further down); the targets are defined in `CMakeLists.txt` and `qt/CMakeLists.txt` under `src/` (exact):

| binary | built when | main sources | role | defined at |
|---|---|---|---|---|
| `gapcoin` | `BUILD_BITCOIN_BIN` (default on) | `riecoin.cpp` | wrapper that starts the other programs | `CMakeLists.txt:310-317` |
| `gapcoind` | `BUILD_DAEMON` (on) | `riecoind.cpp`, `init/riecoind.cpp` | the node | `CMakeLists.txt:319-333` |
| `gapcoin-node` | `ENABLE_IPC` and `BUILD_DAEMON` | `riecoind.cpp`, `init/riecoin-node.cpp` | multiprocess node; installed as an internal component | `CMakeLists.txt:334-345` |
| `gapcoin-cli` | `BUILD_CLI` (on) | `riecoin-cli.cpp`, `init/basic.cpp` | RPC client | `CMakeLists.txt:360-373` |
| `gapcoin-tx` | `BUILD_TX` (follows `BUILD_TESTS`, off) | `riecoin-tx.cpp` | offline transaction tool | `CMakeLists.txt:376-386` |
| `gapcoin-wallet` | `ENABLE_WALLET` and `BUILD_WALLET_TOOL` (follows `BUILD_TESTS`, off) | `riecoin-wallet.cpp`, `init/riecoin-wallet.cpp`, `wallet/wallettool.cpp` | offline wallet tool | `CMakeLists.txt:167-176` |
| `gapcoin-chainstate` | `BUILD_KERNEL_LIB` and `BUILD_UTIL_CHAINSTATE` (off) | `riecoin-chainstate.cpp` | experimental tool on the kernel library; internal | `CMakeLists.txt:394-410` |
| `gapcoin-qt` | `BUILD_GUI` (off) | `qt/main.cpp`, `init/riecoin-qt.cpp` | GUI wallet with a built-in node | `qt/CMakeLists.txt:257-272` |
| `gapcoin-gui` | `BUILD_GUI` and `ENABLE_IPC` | `qt/main.cpp`, `init/riecoin-gui.cpp` | multiprocess GUI; internal | `qt/CMakeLists.txt:277-289` |
{: .ui .celled .compact .table}

A local build configured with `-DBUILD_GUI=ON` (build type RelWithDebInfo; CLI, daemon, IPC and wallet on; ZMQ and tests off) produced `gapcoin`, `gapcoin-cli`, `gapcoin-gui`, `gapcoin-node`, `gapcoin-qt` and `gapcoind` in `build/bin` (measured).

**The `gapcoin` wrapper** maps a command to a program (`riecoin.cpp:87-112`, exact; an unknown command throws "Unrecognized command"). Option `-M` (monolithic) is the default; `-m` selects the multiprocess programs:

| command | runs (default, `-M`) | runs with `-m` |
|---|---|---|
| `gui` | `gapcoin-qt` | `gapcoin-gui` |
| `node` | `gapcoind` | `gapcoin-node` |
| `rpc` | `gapcoin-cli -named` | same |
| `wallet` | `gapcoin-wallet` | same |
| `tx` | `gapcoin-tx` | same |
| `bench` | `bench_gapcoin` | same |
| `chainstate` | `gapcoin-chainstate` | same |
| `test` | `test_gapcoin` | same |
| `test-gui` | `test_gapcoin-qt` | same |
{: .ui .celled .compact .table}

`./build/bin/gapcoin rpc getblockcount` printed `2580656` and exited with code 0 (measured, at a later moment than the snapshot).

**PoWCore** is the proof-of-work library, kept in the tree under `PoWCore/` (1,653 lines; exact line counts):

| file | lines | content |
|---|---|---|
| `PoWCore/PoW.h` | 80 | the `PoW` class (hash, shift, adder, nBits) and `valid()` |
| `PoWCore/PoW.cpp` | 191 | end points, gap and difficulty of one proof |
| `PoWCore/PoWUtils.h` | 154 | fixed-point constants and byte-order helpers |
| `PoWCore/PoWUtils.cpp` | 380 | fixed-point log2, merit, tie-break, difficulty, target size, retarget |
| `PoWCore/Sieve.h` | 134 | sieve interface |
| `PoWCore/Sieve.cpp` | 321 | sieve and Fermat test of the built-in miner |
| `PoWCore/PoWProcessor.h` | 16 | callback the sieve calls for each proof it finds |
| `PoWCore/picosha2.h` | 377 | header-only SHA-256 (MIT, © 2017 okdshin) |
{: .ui .celled .compact .table}

PoWCore is GPLv3, "Copyright (c) 2014-present The Gapcoin developers"; `Sieve.cpp` adds The Riecoin developers from 2017 and `Sieve.h` from 2026 (exact, file headers). Apart from its own headers it includes only C and C++ standard headers, `<gmp.h>`, `<gmpxx.h>`, `<sys/time.h>` and the in-tree `picosha2.h` (exact), so the proof of work needs GMP and nothing else from outside the tree (derived). How the code is used is described on the [proof-of-work page](/pow/).

**Libraries.** The repository-root `CMakeLists.txt` requires GMP unconditionally (line 123, `find_package(GMP MODULE REQUIRED)`), threads (218) and Boost (224, `add_boost_if_needed`); it requires libevent 2.1.8 or newer when any of the daemon, GUI, CLI, tests, bench or fuzz binaries is built (227) and SQLite 3.7.17 or newer when the wallet is enabled (236). ZeroMQ 4.0.0 (244, `WITH_ZMQ`), USDT (255, `WITH_USDT`), Qt 6.2 (270, `BUILD_GUI`) and QRencode (275, `WITH_QRENCODE`) are optional; IPC builds (`ENABLE_IPC`) compile the libmultiprocess subtree in `src/ipc/libmultiprocess` (`src/CMakeLists.txt:23-25`) unless `WITH_EXTERNAL_LIBMULTIPROCESS` (default off, line 126) asks for an installed copy (247-252) (all exact). The `depends/packages` directory (repository root) contains boost, capnp, expat, fontconfig, freetype, gmp, libXau, libevent, the libxcb packages, libxkbcommon, `native_capnp`, `native_libmultiprocess`, `native_qt`, qrencode, qt, `qt_details`, sqlite, systemtap, `xcb_proto`, xproto and zeromq; there is no OpenSSL and no MPFR (exact). The `depends` build, which the release binaries use, pins GMP 6.3.0 (`depends/packages/gmp.mk`, sha256 `a3c2b80201b89e68616f4ad30bc66aee4927c3ce50e33929ca819d5c43538898`, exact); a build against system libraries uses the system's GMP. GMP is the only external library the proof-of-work check calls (derived from the includes above).

**Building.** The repository `README.md` gives these commands for Debian-like systems (exact):

```sh
apt install build-essential cmake pkg-config bsdmainutils python3
apt install libevent-dev libboost-system-dev libboost-filesystem-dev libboost-test-dev libboost-thread-dev qt6-base-dev qt6-tools-dev qt6-l10n-tools qt6-wayland libgmp-dev libsqlite3-dev libqrencode-dev libcapnp-dev capnproto
git clone https://github.com/PrimesClub/Gapcoin.git
cd Gapcoin
cmake -B build -DBUILD_GUI=ON
cmake --build build
```

The programs land in `build/bin`. The README suggests `strip gapcoin-qt` to shrink the GUI binary, `cmake -B build` without `-DBUILD_GUI=ON` for a build without GUI, and `-j N` appended to the build line for N parallel jobs. Release binaries are built deterministically with Guix: set `HOSTS="x86_64-linux-gnu aarch64-linux-gnu x86_64-w64-mingw32"` and run `./contrib/guix/guix-build`; the README asks for at least 40 GB of disk, recommends 16 GB of RAM, expects an hour or more and puts the result in `guix-build-.../output`. It also states: "Tests were not yet adjusted for Gapcoin."

**Build options** (repository-root `CMakeLists.txt`, exact):

| line | option | default |
|---|---|---|
| 106 | `BUILD_BITCOIN_BIN` ("Build gapcoin executable.") | on |
| 107 | `BUILD_DAEMON` | on |
| 108 | `BUILD_GUI` | off |
| 109 | `BUILD_CLI` | on |
| 111 | `BUILD_TESTS` | off |
| 112 | `BUILD_TX` | same as `BUILD_TESTS` |
| 113 | `BUILD_GUI_TESTS` | off; available only with `BUILD_GUI` and `BUILD_TESTS` |
| 115 | `BUILD_UTIL_CHAINSTATE` | off |
| 116 | `BUILD_KERNEL_LIB` ("Build experimental gapcoinkernel library.") | same as `BUILD_UTIL_CHAINSTATE` |
| 117 | `BUILD_KERNEL_TEST` | on with `BUILD_KERNEL_LIB` |
| 119 | `ENABLE_WALLET` | on |
| 120 | `BUILD_WALLET_TOOL` | same as `BUILD_TESTS` (needs the wallet) |
| 122 | `ENABLE_EXTERNAL_SIGNER` | on |
| 124 | `WITH_ZMQ` | off |
| 125 | `ENABLE_IPC` | on, except on Windows |
| 128 | `WITH_USDT` | off |
| 130 | `WITH_QRENCODE` | on with `BUILD_GUI` |
| 133-135 | `BUILD_BENCH`, `BUILD_FUZZ_BINARY`, `BUILD_FOR_FUZZING` | off |
{: .ui .celled .compact .table}

**Licences:**

| component | licence | where stated |
|---|---|---|
| Gapcoin Core 2606 source | MIT | repository `README.md` |
| Gapcoin Core 2606 release binaries | GPLv3, "since Gapcoin Core uses some GPL licensed software" | repository `README.md` |
| PoWCore | GPLv3 | file headers |
| picosha2 | MIT | `PoWCore/picosha2.h` |
| GMP | LGPLv3+ or GPLv2+ | GMP |
| GapMiner | GPLv3+ | its repository |
| gapminer_v2 | GPL-3.0-or-later | its repository |
| gapcoin-stratum | no licence file | its repository |
| tools published on this site | MIT | [the checker section](/pow/#checker) |
{: .ui .celled .compact .table}

**Disk.** A full, unpruned node reported `size_on_disk` 1,019,539,485 bytes (about 1.02 GB) at height 2,580,635 (measured).

**Built-in miner.** The node can mine by itself with `minetoaddress` (`rpc/mining.cpp:425`). Its help, as printed by the node (measured):

```text
minetoaddress "address" threads ( shift sieve primes )

Mine to a specified address.

Arguments:
1. address    (string, required) The address to send the newly generated coins to.
2. threads    (numeric, required) How many threads to use for mining. 0 to stop mining.
3. shift      (numeric, optional, default=25) The shift.
4. sieve      (numeric, optional, default=33554432) The sieve size.
5. primes     (numeric, optional, default=900000) The primes in sieve.

Result:
n    (numeric) Number of threads that were started.

Examples:

Generate blocks to myaddress
> riecoin-cli minetoaddress "myaddress" 16
If you are using the Gapcoin Core wallet, you can get a new address to send the newly generated coins to with:
> riecoin-cli getnewaddress
```

The defaults are set at `rpc/mining.cpp:305-307` and `:464-466` (exact). Each thread grinds the nonce until the header hash exceeds 2^255 − 1, builds a proof-of-work candidate from that hash and runs the PoWCore sieve on it, logging "Gapcoin miner %s primemeter %6.0f primes/s." every 60 s; it starts over when the tip changes, or when the mempool changed and 60 s have passed (`rpc/mining.cpp:374-413`, exact). The hidden `generate` RPCs cannot mine: `GenerateBlock` (`rpc/mining.cpp:175-200`) only increments the nonce and re-runs the proof-of-work check with the template's shift, which `SetNull` leaves at 0 (`primitives/block.h:57`) and `node/miner.cpp` never sets, below the minimum shift of 14 (derived).

**Mining RPCs** (`rpc/mining.cpp`, exact): `getblocktemplate` (821), `getmininginfo` (641), `getnetworkminingpower` (150), `getprioritisedtransactions`, `minetoaddress` (425), `prioritisetransaction`, `submitblock` (1220) and `submitheader` (1271). There is no `getwork`. In a block template, `bits` is printed with `%08x` (line 1185), so the 64-bit nBits shows as up to 16 hex digits: the snapshot tip's 6562007239820904 is `17501c5e8b0668`, 14 digits (derived; difficulty 23.312932881299645). The template has no shift or adder fields, because the miner chooses both, and its version is `0x20000000` (measured). Templates already burn half the fees: `node/miner.cpp:164` sets the reward to half the fees plus the subsidy (exact), so a 2606 template stays valid before and after [height 2,688,000](#height-2688000) (derived).

**External software:**

- **GapMiner** ([gapcoin-project/GapMiner](https://github.com/gapcoin-project/GapMiner), last commit 2020-06-04, GPLv3+) — CPU/GPU miner with default shift 25 (its GPU path forces 64). Solo mode uses `getwork` (`Rpc.cpp:65-67`), which 2606 does not have, so solo mining against a 2606 node cannot work (derived). Its stratum client was not tested against 2606.
- **gapcoin-stratum** ([benxy031/gapcoin-stratum](https://github.com/benxy031/gapcoin-stratum), 2015, no licence file) — pool server. It reads `getblocktemplate` (`lib/bitcoin_rpc.py:71-77`), takes the version from the template (`lib/block_template.py:48`), parses `bits` as a hex string (line 50) and packs it as a 64-bit little-endian integer (line 87), so the 14-digit `bits` string parses (derived). Not tested against 2606.
- **gapminer_v2** ([benxy031/Gap_miner_v2](https://github.com/benxy031/Gap_miner_v2), GPL-3.0-or-later) — CRT-cover GPU miner. Solo mode uses `getblocktemplate` (`new_src/main.c:138`, `new_src/main.c:1139`) and `submitblock` (`new_src/gapcoin_rpc.c:522`), with submission off unless `--enable-submission` is given (`new_src/main.c:398`, `:479`); pool mode is a getwork-style JSON stratum client. **It is in production against 2606**: the fleet runs it with `--enable-submission` against a node whose data directory is `~/.gapcoin2606`, and its blocks are on the chain — of blocks 2,580,274-2,580,773, 498 pay the same `gap1…` native segwit address, and 299 of blocks 2,580,474-2,580,773 carry shift 509, the CRT-cover shift its command line sets, where the built-in miner uses 25 (measured; the one remaining block, 2,580,677, has version 2 and shift 25, the 0.9.2-era combination noted under [height 2,688,000](#height-2688000)). A block paying a native segwit coinbase cannot come from 0.16.3 (derived), so the acceptance of these blocks also proves the node is 2606.

Download links for all of these are on the [Downloads](/downloads/) page.

<h3 class="ui teal header" id="chains">Chains</h3>

Gapcoin Core 2606 knows three chains. Values from `kernel/chainparams.cpp` (main 78-136, testnet 152-200, regtest 217-292), `chainparamsbase.cpp:36-46` (RPC ports) and `common/args.cpp:851-874` (data directories), all exact unless marked:

| parameter | main | testnet | regtest |
|---|---|---|---|
| magic bytes | `d1 df e6 f9` | `0b 11 09 07` | `fa bf b5 da` |
| P2P port | 31469 | 19661 | 18444 |
| RPC port | 31397 | 19609 | 18443 |
| data subdirectory | none | `testnet2606` | `regtest` |
| genesis hash | `e798f3ae…89ff6cb0` | `cee5f695…e5bb17cc` | same as main |
| genesis nonce, shift, adder | 13370, 20, 1023209 | 1, 20, 281 | same as main |
| target spacing | 150 s | 300 s (used only for blocks 1 and 2, derived) | 150 s |
| `nBitsMin` | 16 · 2^48 | 2^48 | 16 · 2^48 |
| effective difficulty floor | 16 | 16 (derived) | 16 |
| halving interval | 420,000 | 420,000 | 150 |
| `fPowNoRetargeting` | false | false | true (not honoured, see [quirks](/pow/#quirks)) |
| minimum chain work | `0x213622b9ddf093` (comment: 2478511) | 0 | 0 |
| assume-valid block | height 2,476,000 | genesis | none |
| known header batches | 1,239 batches of 2,000 (heights 1 to 2,478,000) | none | none |
| assumeutxo snapshot | height 2,476,000 | none | test entries at heights 110, 200 and 299 |
| prune after height | 100,000 | 1,000 | 1,000 (100 with fast prune) |
| bech32 prefix | `gap` | `tgap` | `rric` |
| extended keys | `xpub` / `xprv` | `tpub` / `tprv` | `tpub` / `tprv` |
| legacy address prefixes | 38 (`G`) / 5 | 38 / 5 | 38 / 5 |
{: .ui .celled .compact .table}

The full testnet genesis hash is `cee5f695d016eda5137a820588ea1891eb107bb94daccff819849507e5bb17cc`. The main assume-valid block is `898e8e515a355586f6ed0fdc9aa512974f3e948dbb929c4df6906cfb9328c8e2` (height 2,476,000); its assumeutxo entry has serialized hash `79e06f27b58ba5449b7ecad54ffee3d000ed82b3ae070b17bda4cb0b7139adf7` and 2,689,488 transactions (exact). The base data directory is `~/.gapcoin2606` on Linux, `~/Library/Application Support/Gapcoin2606` on macOS and `%LOCALAPPDATA%\Gapcoin2606` on Windows, and the configuration file is `gapcoin.conf` (`common/args.cpp:38`) (exact).

The retarget always calls PoWUtils' `next_difficulty` with `testnet` set to false (`pow.cpp:51`), so every chain has the floor 16 · 2^48 and steers toward 150 s per block; testnet's 300 s spacing only enters for blocks 1 and 2, and its genesis difficulty of 1 forces block 1 to difficulty 16 (derived; the [checker](/pow/#checker) reproduces the jump). Regtest's `fPowNoRetargeting` is read only by `MineBlocksOnDemand()`, so regtest retargets like main (derived). Details are in the [retarget section](/pow/#retarget).

<h3 class="ui teal header" id="consensus">Consensus rules</h3>

The rules a main-chain block must satisfy in 2606 (exact; `validation.cpp` unless another file is named):

- **Proof of work** — the prime gap encoded in the header must reach the difficulty in nBits; see [Gapcoin proof of work](/pow/). Failure: `short-gap` (3707).
- **Difficulty** — nBits must equal the retarget result for the parent (3946-3948, `bad-diffbits`).
- **Size** — block weight at most 2,000,000 (`consensus/consensus.h:18`; 4044-4045, `bad-blk-weight`), and four times the size without witness data within the same limit, so at most 500,000 bytes (3821-3822, `bad-blk-length`); for blocks with `nTime` at or below 1706630867 both checks use 7,663,464 instead (3817-3820, 4040-4043).
- **Signature operations** — cost at most 40,000 (`consensus/consensus.h:20`).
- **Coinbase maturity** — 100 blocks (`consensus/consensus.h:22`).
- **Amounts** — `MAX_MONEY` is 84,000,000 GAP (`consensus/amount.h:27`); it bounds amounts and is not the issuance schedule.
- **BIP34** — the coinbase starts with the block height, from height 1 (4012-4020, `bad-cb-height`).
- **Script rules** — segwit and the BIP65/66/CSV rules are always active (2243-2248).
- **Timestamps** — later than the median of the previous 11 blocks (3958-3959, `chain.h:245`), at most 15 s ahead of the node's clock (3962-3966, `chain.h:34`; 7,200 s on regtest), and from 2,688,000 not more than 15 s before the parent (3969-3971).
- **Version** — at least 2, and at least 4 from 2,688,000 (3974-3977).
- **Coinbase value** — at most subsidy plus fees, and from 2,688,000 at most subsidy plus half the fees (2489-2494).
- **Minimum fee** — in blocks with `nTime` above 1813000000, every transaction except the coinbase pays at least 1 pie per virtual byte (2412-2413; `consensus/tx_verify.cpp:222-228`; `consensus/consensus.h:33-34`).
- **Disabled output** — one specific witness version 1 output cannot be spent above spend height 2,662,380; a general blacklist applies above 2,474,000 and is empty (`consensus/tx_verify.cpp:181-186`).
- **Checkpoint** — no fork below the assume-valid block (3950-3955).

**Order of header checks.** `AcceptBlockHeader` runs the contextual checks (difficulty, timestamps, version; line 4082) before the proof-of-work check (line 4087), so a header with the wrong nBits is rejected as `bad-diffbits` before any primality test is run (derived).

**Known header batches.** During the first sync, a batch of exactly 2,000 headers (`MAX_HEADERS_RESULTS`, `net_processing.h:51`) that matches one of the 1,239 known batches in `kernel/checkpointdata.h`, recognised by a hash of the serialized headers together with the start height and size, is accepted without the proof-of-work check (4106-4110). The comment there reads: "PoW Check in Riecoin is quite expensive and makes Initial Sync very long, recognize existing Batches of Headers and don't check the PoW for them." Batches of the wrong size or unknown batches during the first sync count as misbehaviour (`net_processing.cpp:2717-2731`).

**Assume-valid.** A block that is an ancestor of the assume-valid block (height 2,476,000 on main) is accepted without the proof-of-work check, provided the best known header descends from it and has at least the minimum chain work (4187-4198 in `AcceptBlock`, 4263-4279 in `ProcessNewBlock`). Starting the node with `-assumevalid=0` sets the assume-valid hash to zero (`node/chainstatemanager_args.cpp:43`), and blocks are then checked down to genesis (derived). The [checker](/pow/#checker) is an independent way to re-check old blocks.

**Rejection codes** (`validation.cpp` unless another file is named; exact):

| code | line | meaning |
|---|---|---|
| `short-gap` | 3707 | proof of work failed |
| `bad-diffbits` | 3948 | nBits differs from the retarget |
| `time-too-old` | 3959, 3971 | not after the median time past; from 2,688,000 also more than 15 s before the parent |
| `time-too-new` | 3966 | more than 15 s in the future |
| `bad-version(0x…)` | 3977 | version below 2, or below 4 from 2,688,000 |
| `bad-fork-prior-to-checkpoint` | 3954 | fork below the assume-valid block |
| `bad-cb-amount` | 2493 | coinbase pays too much |
| `bad-cb-height` | 4018 | coinbase height mismatch (BIP34) |
| `bad-cb-missing`, `bad-cb-multiple` | 3826, 3829 | first transaction is not a coinbase, or more than one coinbase |
| `bad-txnmrklroot` | 3721 | merkle root mismatch |
| `bad-witness-nonce-size`, `bad-witness-merkle-match`, `unexpected-witness` | 3758, 3771, 3785 | witness commitment errors |
| `bad-blk-length`, `bad-blk-weight` | 3822, 4045 | size or weight limit |
| `bad-txns-nonfinal` | 2437, 4008 | non-final transaction |
| `duplicate-invalid`, `prev-blk-not-found`, `bad-prevblk` | 4065, 4075, 4080 | header already known invalid, unknown parent, invalid parent |
| `bad-txns-fee-belowmin` | `consensus/tx_verify.cpp:222-228` | fee below 1 pie/vB |
| `bad-txns-disabled-script` | `consensus/tx_verify.cpp:183`, `:186` | spends the disabled output |
| `bad-txns-premature-spend-of-coinbase` | `consensus/tx_verify.cpp:190` | coinbase spent before 100 confirmations |
{: .ui .celled .compact .table}

<h3 class="ui teal header" id="changes">Changes since 0.16.3</h3>

Compared at 0.16.3 commit `6828bdebf` (2021-06-01) and 2606 commit 0378045; exact unless marked:

| item | 0.16.3 | 2606 |
|---|---|---|
| based on | Bitcoin Core 0.16.3 | Riecoin Core 2606 (Bitcoin Core 31.99 line) |
| P2P magic, P2P port, genesis | `d1 df e6 f9`, 31469, `e798f3ae…` | unchanged |
| protocol version | 70015 | 260600 (measured) |
| maximum block weight | 4,000,000 | 2,000,000 (7,663,464 for `nTime` at or below 1706630867) |
| maximum sigops cost | 80,000 | 40,000 |
| `MAX_MONEY` | 21,000,000 GAP | 84,000,000 GAP |
| future block time limit | 7,200 s | 15 s |
| BIP34 from height | 5,555,555 | 1 |
| BIP65 and BIP66 from height | 9,999,999 | always |
| segwit | never active | always active |
| launch ramp (subsidy rising as h²/1152² below block 1,152) | in the code | removed |
| fees | all to the miner | half burned from 2,688,000 |
| minimum fee in blocks | none | 1 pie/vB for `nTime` above 1813000000 |
| chain work arithmetic | MPFR | `std::exp` in double precision |
| PoWCore | git submodule | in the tree |
| GMP | 6.1.2 | 6.3.0 |
| `depends` packages (`depends/packages/packages.mk`) | always boost, openssl, libevent, zeromq, gmp, mpfr; bdb (wallet), miniupnpc (UPnP) and Qt with qrencode, protobuf, zlib unless switched off | always gmp; boost, libevent, sqlite (wallet), zeromq, capnp (IPC), systemtap (USDT on Linux), Qt and qrencode, each on unless switched off with a `NO_` variable (IPC is off by default on Windows) |
| `getwork` RPC | present | removed |
| wallet | Berkeley DB `wallet.dat` | SQLite descriptor wallet |
| data directory | `~/.gapcoin` | `~/.gapcoin2606` |
| testnet data subdirectory | `testnet3` | `testnet2606` |
| RPC ports main, testnet, regtest | 31397, 19609, 18445 | 31397, 19609, 18443 |
| bech32 prefixes main, testnet, regtest | `gp`, `gpt`, `gprt` | `gap`, `tgap`, `rric` |
| witness version 0 address checksum | bech32 | bech32m |
| private key format | WIF, version 97 | "prv" + 64 hex digits |
| extended key prefixes | `gpxp` / `gpxv` | `xpub` / `xprv` (`tpub` / `tprv` on test chains) |
| testnet legacy address prefixes | 111 / 196 | 38 / 5, same as main |
| regtest halving interval | 1,200 | 150 |
| testnet difficulty | floor 1; a block more than 100 × 150 s after its parent may use difficulty 1 | floor 16, no special rule |
{: .ui .celled .compact .table}

<h3 class="ui teal header" id="height-2688000">Height 2,688,000</h3>

2606 contains rules that switch on later on main, to give older nodes time to upgrade (exact):

| change | activates on main | rule | source |
|---|---|---|---|
| disabled output | spend height above 2,662,380 | one witness version 1 output (program `c19e658a…4b548b24`) becomes unspendable | `consensus/tx_verify.cpp:181-183` |
| fee burn | block 2,688,000 | the coinbase may claim only subsidy plus half the fees | `validation.cpp:2489-2494` |
| stricter timestamp | block 2,688,000 | a block may not be more than 15 s older than its parent | `validation.cpp:3969-3971` |
| version 4 | block 2,688,000 | blocks with version 2 or 3 are rejected | `validation.cpp:3974-3977` |
| minimum fee | `nTime` above 1813000000 (2027-06-14 19:06:40 UTC) | every transaction in a block pays at least 1 pie/vB | `validation.cpp:2412-2413`, `consensus/tx_verify.cpp:222-228` |
{: .ui .celled .compact .table}

On testnet and regtest the fee burn, stricter timestamp and version 4 rules apply from the start; testnet always enforces the minimum fee and regtest never does (derived from the conditions below). The full output program is `c19e658a0ed6120f8db45a28bce492e1c95700809127ee5e152995784b548b24`. The comments that state the intent (exact):

```cpp
// validation.cpp:2412
// Enforce Minimum Fee like Riecoin after giving plenty of time for the Gapcoin Nodes to Upgrade to 2606+.
// validation.cpp:2413
const bool enforceMinFee((pindex->nTime > 1813000000 && m_chainman.GetParams().GetChainType() != ChainType::REGTEST) || m_chainman.GetParams().GetChainType() == ChainType::TESTNET); // A few Functional Tests need to be adjusted.
// validation.cpp:2490
if (m_chainman.GetParams().GetChainType() == ChainType::MAIN && pindex->nHeight < 2688000) // Give plenty of time for the Gapcoin Nodes to Upgrade to 2606+ before enforcing.
// validation.cpp:3969
if (nHeight >= 2688000 || chainman.GetParams().GetChainType() != ChainType::MAIN) { // Enforce Stricter Timestamp Check like Riecoin after giving plenty of time for the Gapcoin Nodes to Upgrade to 2606+.
// validation.cpp:3976
(block.nVersion < 4 && (nHeight >= 2688000 || chainman.GetParams().GetChainType() != ChainType::MAIN))) { // Give plenty of time for the Gapcoin Nodes to Upgrade to 2606+ before rejecting these Blocks.
// consensus/tx_verify.cpp:182
if (nSpendHeight > 2662380) // Limit Hard Fork Risk from recently disabled Script by giving enough time to upgrade to 2511+.
```

**Who is affected.** In the 2,000 blocks up to the snapshot tip, 9 had version 2 and shift 25: heights 2,578,816, 2,578,969, 2,579,068, 2,579,599, 2,579,739, 2,579,885, 2,580,136, 2,580,210 and 2,580,448; all others had version `0x20000000` (measured). Version 2 and shift 25 are the defaults of the 0.9.2 client's miner, so these blocks may come from miners built on that code (hypothesis). From 2,688,000 such blocks are rejected. Older blocks show what the stricter timestamp rule removes: of 5,213 consecutive block pairs checked for the [proof-of-work page](/pow/#retarget), 18 blocks are more than 15 s older than their parent, the largest steps back being 771 s (block 1,715,206) and 734 s (block 1,184,911) (measured). They stay valid, because the rule applies only from 2,688,000.

**When.** Projected dates, counted from the snapshot tip (2,580,577 at 2026-12-09 23:39:30 UTC) at four candidate block spacings (derived):

| height | blocks after the tip | at 140.5 s (last 2,000 blocks) | at 144.28 s (retarget equilibrium) | at 148.40 s (whole chain) | at 150 s (target) |
|---|---|---|---|---|---|
| 2,662,380 | 81,803 | 2027-04-22 | 2027-04-25 | 2027-04-29 | 2027-05-01 |
| 2,688,000 | 107,423 | 2027-06-02 | 2027-06-07 | 2027-06-12 | 2027-06-14 |
| 2,940,000 (next halving) | 359,423 | 2028-07-16 | 2028-08-01 | 2028-08-18 | 2028-08-24 |
{: .ui .celled .compact .table}

At the 150 s target, block 2,688,000 and the minimum-fee time 1813000000 fall on the same day (derived). Why the chain averages less than 150 s is explained in the [retarget section](/pow/#retarget).

**What miners and pools need** (derived): blocks of version 4 or higher (2606 templates use `0x20000000`), a coinbase that claims at most subsidy plus half the fees (2606 templates already do), timestamps no earlier than 15 s before the parent, and, after time 1813000000, only transactions paying at least 1 pie/vB (2606 already keeps cheaper transactions out of its mempool on every chain except regtest, `validation.cpp:890-892`, so its templates never contain them). Nodes older than 2606 do not enforce these rules, so from 2,688,000 they can accept blocks that 2606 rejects.

**Moving a wallet.** 2606 has no Berkeley DB support and no `migratewallet` RPC (exact, searched at commit 0378045), so it cannot open a 0.16.3 `wallet.dat` (derived). The route described on the [Downloads](/downloads/) page is: create a wallet in 2606, get a legacy address with `getnewaddress "" legacy` (it starts with `G`) and send the funds to it from the old wallet. 0.16.3 cannot send to `gap1` addresses, because it expects bech32 with the prefix `gp` (derived). Descriptors can be imported with `importdescriptors` (`wallet/rpc/backup.cpp:326`) and listed with `listdescriptors` (489).

<h3 class="ui teal header" id="addresses">Addresses and keys</h3>

- **Legacy addresses** — P2PKH version byte 38 (addresses start with `G`) and P2SH version byte 5 (start with `3`), hard-coded for all three chains (`key_io.cpp:71-82`, exact).
- **Segwit addresses** — every witness version, including version 0, is encoded with bech32m (`key_io.cpp:32-65`), and decoding requires bech32m (`key_io.cpp:126-127`) (exact). Bitcoin encodes version 0 with bech32 (BIP173) and only later versions with bech32m (BIP350), so a version 0 address made by a Bitcoin-style library with the `gap` prefix fails the checksum in 2606 (measured, table below).
- **Private keys** — not WIF: "prv" followed by 64 hex digits, always for a compressed public key (`key_io.cpp:200-225`, exact).
- **Extended keys** — `xpub` / `xprv` on main, `tpub` / `tprv` on testnet and regtest (exact).

The private key 1 shows the formats. **This key is public; never send funds to its addresses.**

```sh
K=prv0000000000000000000000000000000000000000000000000000000000000001
for f in pkh tr; do
  d=$(gapcoin-cli getdescriptorinfo "$f($K)" | jq -r .descriptor)
  echo "$d $(gapcoin-cli deriveaddresses "$d" | jq -r '.[0]')"
done
```

Output (measured):

```text
pkh(0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798)#e48zzw02 GUXByHDZLvU4DnVH9imSFckt3HEQ5cFgE5
tr(79be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798)#gxjkeue2 gap1pmfr3p9j00pfxjh0zmgp99y8zftmd3s5pmedqhyptwy6lm87hf5ss74l97s
```

`validateaddress` on four encodings of the same 20-byte program `751e76e8199196d454941c45d1b3a323f1433bd6` (measured):

| address | encoding | result |
|---|---|---|
| `gap1qw508d6qejxtdg4y5r3zarvary0c5xw7k6qpqn2` | bech32m, prefix `gap` | valid, witness version 0 |
| `gap1qw508d6qejxtdg4y5r3zarvary0c5xw7k0u3vkg` | bech32, prefix `gap` | invalid, "Invalid checksum" |
| `gp1qw508d6qejxtdg4y5r3zarvary0c5xw7kqpjcp3` | 0.16.3 style, prefix `gp` | invalid, "Invalid checksum" |
| `GUXByHDZLvU4DnVH9imSFckt3HEQ5cFgE5` | legacy P2PKH | valid |
{: .ui .celled .compact .table}

<h3 class="ui teal header" id="snapshot">Network snapshot</h3>

Taken 2026-12-09 23:45:08 UTC from a fully synced 2606 node (measured):

- **Tip** — block 2,580,577 at 2026-12-09 23:39:30 UTC: difficulty 23.31293288129964, shift 509, gap 12,582, merit 23.75694484308226, version `0x20000000`.
- **Supply** — 18,114,285.65837028 GAP in 951,841 unspent outputs of 886,509 transactions (`gettxoutsetinfo`).
- **Subsidy** — 0.36426457 GAP per block after 6 halvings; the next halving is at 2,940,000. The subsidy follows the difficulty, see the [subsidy section](/pow/#subsidy).
- **Mining power** — `getnetworkminingpower` returned 108,202,979.4 over 120 blocks and 86,941,413.3 over 2,000 blocks. In Gapcoin this is chain work per second, the sum of e^d over the window divided by its duration (derived; see [chain work](/pow/#chainwork)). For comparison, e^d at the tip difficulty divided by 150 s is 8.88·10^7, and divided by 140.5 s is 9.48·10^7.
- **Last 2,000 blocks** (2,578,578 to 2,580,577) — versions `0x20000000` ×1,991 and `0x2` ×9; shifts 509 ×1,988, 25 ×9, 32 ×3; spacing mean 140.5 s, median 97.5 s, minimum 1 s, maximum 992 s; block weights 772 to 1,004.

Mean block spacing by era, from block timestamps (measured):

| heights | dates | mean spacing (s) |
|---|---|---|
| 0-100k | 2014-10-21 to 2015-04-01 | 139.6 |
| 100k-200k | to 2015-09-12 | 142.2 |
| 200k-400k | to 2016-08-16 | 146.2 |
| 400k-600k | to 2017-07-17 | 144.7 |
| 600k-800k | to 2018-06-28 | 149.7 |
| 800k-1M | to 2019-05-29 | 144.6 |
| 1M-1.2M | to 2020-04-25 | 143.4 |
| 1.2M-1.4M | to 2021-03-26 | 144.9 |
| 1.4M-1.6M | to 2022-02-24 | 144.6 |
| 1.6M-1.8M | to 2023-02-06 | 149.9 |
| 1.8M-2M | to 2024-01-18 | 149.3 |
| 2M-2.2M | to 2025-02-14 | 169.9 |
| 2.2M-2.4M | to 2026-01-27 | 149.8 |
| 2.4M-2.5M | to 2026-07-20 | 150.7 |
| 2.5M-tip | to 2026-12-09 | 152.9 |
| whole chain | 2014-10-21 to 2026-12-09 | 148.4 |
{: .ui .celled .compact .table}

Reading the slower eras, such as 2M-2.2M, as periods of falling hash rate is a hypothesis; the retarget's own bias is explained in the [retarget section](/pow/#retarget).

<h3 class="ui teal header" id="quirks">Quirks</h3>

Harmless oddities found while reading the source, outside the proof of work (those are on the [proof-of-work page](/pow/#quirks)):

- `rpc/blockchain.cpp:153` and `:214` declare an `nBitsMin` parameter typed `uint32_t` that is passed along (682, 901) but never used (exact).
- The licence line of the repository `README.md` spells "Gaocoin" (exact).
- `kernel/chainparams.h:29-45` has the comment typos "batck" and "fron" (exact).
- The last known header batch ends at 2,478,000, beyond the assume-valid block at 2,476,000 (derived).
- The main minimum chain work `0x213622b9ddf093` is one less than the chain work measured at block 2,478,511, `0x213622b9ddf094` (measured).
- The block-weight exception (`validation.cpp:3817-3820` and `:4040-4043`) names "2082094" as the latest block above the limit and "2082092" as the heaviest, but Gapcoin's block 2,082,094 has time 1718024179 (2024-06-10), after the cut-off 1706630867 (2024-01-30 16:07:47 UTC); the last Gapcoin block at or before the cut-off is 2,006,950 (measured). The heights in the comment are Riecoin's (derived).
- `validation.cpp:2307` still speaks of "the rule against blocks more than 2 hours in the future"; the limit is 15 s (`chain.h:34`) (exact).
- `consensus/tx_verify.cpp:182` asks to "upgrade to 2511+", while the other upgrade comments say 2606+ (exact).
- The comments at `common/args.cpp:853-855` give Riecoin's data directories (exact).
- The `gapcoin` wrapper's help (`riecoin.cpp:24-39`) names riecoin programs, and RPC help examples print `riecoin-cli` (`rpc/util.cpp:186`, `:191`) (exact; the `minetoaddress` help above shows it).
- Testnet and regtest reuse main's legacy prefixes 38 and 5, unlike 0.16.3's 111 and 196 on testnet (exact).
- `kernel/chainparams.cpp:115` and `:185` say "Todo: make/port Seeder for Riecoin and add Seeders here" (exact).

<h3 class="ui teal header" id="traces">Riecoin traces</h3>

At commit 0378045, 796 lines under `src/` contain "riecoin" in any letter case and 65 contain "Riecoin address" (measured with `git grep`). Most are names and help texts inherited with the code; none was found to change the Gapcoin rules. Examples (exact):

- Source and resource file names: `riecoin.cpp`, `riecoind.cpp`, `riecoin-cli.cpp`, `riecoin-tx.cpp`, `riecoin-wallet.cpp`, `riecoin-chainstate.cpp`, `init/riecoin-*.cpp`, `riecoin-res.rc`, `riecoind-res.rc`, `riecoin-cli-res.rc`, `riecoin-tx-res.rc`, `riecoin-wallet-res.rc`, `qt/res/riecoin-qt-res.rc`, `kernel/riecoinkernel_wrapper.h`.
- Library targets: `riecoinkernel`, `riecoinqt`, `riecoin_node`, `riecoin_common`, `riecoin_util`, `riecoin_ipc`, `riecoin_wallet`.
- CMake comments "# Riecoin wrapper executable that can call other executables.", "# Riecoin Core riecoind." and "# Riecoin Core RPC client"; the `ENABLE_IPC` description still says "bitcoin-qt", and the wrapper's `rpc` entry is commented "bitcoin rpc".
- `kernel/checkpointdata.h` carries "Copyright (c) 2025-present The Riecoin developers" (MIT) and the include guard `RIECOIN_KERNEL_CHECKPOINTDATA_H`.
- Regtest uses the bech32 prefix `rric`, commented "Use same as Riecoin to avoid having to adjust Tests again." (`kernel/chainparams.cpp:292`).
- `consensus/consensus.h:34` labels `MIN_FEERATE = 1000` as "rie per kvB" (1,000 pies per kvB, that is 1 pie/vB).
- `getnetworkminingpower`'s doc comment speaks of constellation length and "Difficulty^(Constellation Length + 2.3)", and its default window of `height % 2016 + 1` blocks follows a 2,016-block period that Gapcoin, retargeting every block, does not have (derived).
- `rpc/node.cpp:285` mentions "riecoin-cli and the GUI".
- Two design comments say "like Riecoin", for the minimum fee (`validation.cpp:2412`) and the stricter timestamp (3969), and the header-batch shortcut (4106) is justified by the cost of the PoW check "in Riecoin".
