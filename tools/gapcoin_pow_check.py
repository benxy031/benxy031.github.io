#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 benxy031
"""Independent checker for the Gapcoin proof of work.

A from-scratch re-implementation of the block-header proof-of-work rules of
Gapcoin Core 2606 (src/PoWCore/PoW.cpp, src/PoWCore/PoWUtils.cpp,
src/pow.cpp): end points, fixed-point log2, merit, difficulty, target size
and the per-block difficulty retarget.  Gapcoin Core is the reference; this
file is an aid for implementers and reviewers, not consensus code.

Primality.  With gmpy2 installed the checker calls the same GMP functions as
the node, mpz_probab_prime_p(n, 25) and mpz_nextprime.  Without gmpy2 it
falls back to a pure-Python Baillie-PSW test (slower).  The two engines can
only disagree on a number that is a BPSW pseudoprime; none is known.

Examples:
  gapcoin-cli getblockheader $(gapcoin-cli getblockhash 646118) false \\
      | python3 gapcoin_pow_check.py header -
  python3 gapcoin_pow_check.py pow --hash 972f786a...4aa6ac --shift 32 \\
      --adder 1285499 --bits 5898218199951028
  python3 gapcoin_pow_check.py next-difficulty --bits 4503599627370496 --timespan 60
  python3 gapcoin_pow_check.py selftest

See https://benxy031.github.io/pow/ for the specification this implements.
"""

import argparse
import hashlib
import json
import math
import os
import sys
import time

__version__ = "1.0"

U64 = (1 << 64) - 1
TWO48 = 1 << 48
LOG2E_112 = 0x171547652B82FE1777D0FFDA0D23A  # floor(log2(e) * 2^112)
LOG2E_64 = 0x171547652B82FE177  # floor(log2(e) * 2^64)
LOG_150_48 = 0x502B8FEA053A6  # floor(ln(150) * 2^48)
MIN_DIFFICULTY = 16 * TWO48
MIN_TEST_DIFFICULTY = TWO48
MIN_SHIFT = 14
MAX_SHIFT = 1024
TARGET_SPACING = 150  # mainnet nPowTargetSpacing, seconds
HEADER_PREFIX = 84  # bytes hashed: nVersion .. nNonce


# ---------------------------------------------------------------- primality

class Gmpy2Engine:
    name = "gmpy2"

    def __init__(self):
        import gmpy2
        self._g = gmpy2
        self.description = "gmpy2 %s (%s)" % (gmpy2.version(), gmpy2.mp_version())

    def is_probab_prime(self, n):
        return bool(self._g.is_prime(n, 25))

    def next_prime(self, n):
        return int(self._g.next_prime(n))


class PythonEngine:
    """Baillie-PSW: strong base-2 Miller-Rabin plus strong Lucas (Selfridge A)."""

    name = "python"
    description = "pure Python Baillie-PSW (no gmpy2)"
    _SMALL = [p for p in range(2, 1000) if all(p % q for q in range(2, math.isqrt(p) + 1))]
    _SMALL_PRODUCT = math.prod(_SMALL)
    _SIEVE_LIMIT = 1 << 20
    _SEGMENT = 1 << 15

    def __init__(self):
        self._sieve_primes = None

    def is_probab_prime(self, n):
        if n < 1000:
            return n in self._SMALL
        if math.gcd(n, self._SMALL_PRODUCT) != 1:
            return False
        if n < 1000 * 1000:
            return True
        return self._strong_base2(n) and self._strong_lucas(n)

    def next_prime(self, n):
        if n < self._SIEVE_LIMIT:
            c = max(n + 1, 2)
            while not self.is_probab_prime(c):
                c += 1
            return c
        primes = self._primes()
        seg = self._SEGMENT
        zero = memoryview(bytes(seg))
        base = n + 1
        while True:
            alive = bytearray(b"\x01") * seg
            for p in primes:
                r = (-base) % p
                if r < seg:
                    alive[r::p] = zero[: (seg - 1 - r) // p + 1]
            i = alive.find(1)
            while i != -1:
                c = base + i
                if self._strong_base2(c) and self._strong_lucas(c):
                    return c
                i = alive.find(1, i + 1)
            base += seg

    def _primes(self):
        if self._sieve_primes is None:
            lim = self._SIEVE_LIMIT
            s = bytearray(b"\x01") * lim
            s[0:2] = b"\x00\x00"
            for i in range(2, math.isqrt(lim) + 1):
                if s[i]:
                    s[i * i::i] = bytes((lim - 1 - i * i) // i + 1)
            self._sieve_primes = [i for i in range(lim) if s[i]]
        return self._sieve_primes

    @staticmethod
    def _strong_base2(n):
        d = n - 1
        s = (d & -d).bit_length() - 1
        d >>= s
        x = pow(2, d, n)
        if x == 1 or x == n - 1:
            return True
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                return True
        return False

    @staticmethod
    def _jacobi(a, n):
        a %= n
        result = 1
        while a:
            while not a & 1:
                a >>= 1
                if (n & 7) in (3, 5):
                    result = -result
            a, n = n, a
            if (a & 3) == 3 and (n & 3) == 3:
                result = -result
            a %= n
        return result if n == 1 else 0

    @classmethod
    def _strong_lucas(cls, n):
        r = math.isqrt(n)
        if r * r == n:
            return False
        D = 5
        while True:
            j = cls._jacobi(D, n)
            if j == -1:
                break
            if j == 0:
                return False
            D = -D - 2 if D > 0 else -D + 2
        P, Q = 1, (1 - D) // 4
        d, s = n + 1, 0
        while not d & 1:
            d >>= 1
            s += 1
        inv2 = (n + 1) // 2
        U, V, Qk = 1, P, Q % n
        for bit in bin(d)[3:]:
            U = U * V % n
            V = (V * V - 2 * Qk) % n
            Qk = Qk * Qk % n
            if bit == "1":
                U, V = (P * U + V) * inv2 % n, (D * U + P * V) * inv2 % n
                Qk = Qk * Q % n
        if U == 0 or V == 0:
            return True
        for _ in range(s - 1):
            V = (V * V - 2 * Qk) % n
            Qk = Qk * Qk % n
            if V == 0:
                return True
        return False


def make_engine(choice="auto"):
    if choice in ("auto", "gmpy2"):
        try:
            return Gmpy2Engine()
        except ImportError:
            if choice == "gmpy2":
                raise SystemExit("error: gmpy2 is not installed (pip install gmpy2)")
    return PythonEngine()


# ---------------------------------------------------- consensus arithmetic

def mpz_log2(src, accuracy):
    """PoWUtils::mpz_log2: log2(src) * 2^accuracy, computed bit by bit."""
    lg = max(src.bit_length(), 1) - 1
    shift = (accuracy + lg) & 0xFFFFFFFF
    log = lg << accuracy
    n = src << accuracy
    bits = 0
    while True:
        tmp = n >> shift
        while tmp < 2 and bits <= accuracy:
            n = (n * n) >> shift
            tmp = n >> shift
            bits += 1
        if bits > accuracy:
            break
        log += 1 << (accuracy - bits)
        n >>= 1
    return log


def le_bytes(n):
    """mpz_export(.., -1, 1, -1, 0, n): minimal little-endian bytes, b'' for 0."""
    return n.to_bytes((n.bit_length() + 7) // 8, "little")


def sha256d(data):
    return hashlib.sha256(hashlib.sha256(data).digest()).digest()


def merit_u64(start, end, log2_start=None):
    ld = mpz_log2(start, 64) if log2_start is None else log2_start
    return ((end - start) * LOG2E_112 // ld) & U64


def rand_u64(start, end):
    h = sha256d(le_bytes(start) + le_bytes(end))
    r = 0
    for i in range(0, 32, 8):
        r ^= int.from_bytes(h[i:i + 8], "little")
    return r


def min_gap_distance_merit(log2_start):
    v = (2 * LOG2E_112) // log2_start
    return (v & U64) if v else 1


def difficulty_u64(start, end, log2_start=None):
    ld = mpz_log2(start, 64) if log2_start is None else log2_start
    return (merit_u64(start, end, ld) + rand_u64(start, end) % min_gap_distance_merit(ld)) & U64


def target_size(start, bits, log2_start=None):
    ld = mpz_log2(start, 64) if log2_start is None else log2_start
    return (ld * bits // LOG2E_112) & U64


_LOG_ACTUAL = {}


def _log_actual(timespan):
    v = _LOG_ACTUAL.get(timespan)
    if v is None:
        v = (mpz_log2(timespan, 112) // LOG2E_64) & U64
        if len(_LOG_ACTUAL) < 65536:
            _LOG_ACTUAL[timespan] = v
    return v


def next_difficulty(difficulty, actual_timespan, testnet=False):
    """PoWUtils::next_difficulty, uint64 arithmetic emulated exactly."""
    la = _log_actual(actual_timespan)
    lt = LOG_150_48
    shift = 6 if la > lt else 8
    nxt = (difficulty + (lt >> shift)) & U64
    nxt = (nxt - (la >> shift)) & U64
    if la > lt and difficulty < (la >> shift) - (lt >> shift):
        nxt = MIN_TEST_DIFFICULTY if testnet else MIN_DIFFICULTY
    if la < lt and U64 - ((lt >> shift) - (la >> shift)) < difficulty:
        nxt = U64
    up = (difficulty + TWO48) & U64
    if nxt > up:
        nxt = up
    down = (difficulty - TWO48) & U64
    if nxt < down:
        nxt = down
    if testnet and nxt < MIN_TEST_DIFFICULTY:
        nxt = MIN_TEST_DIFFICULTY
    elif not testnet and nxt < MIN_DIFFICULTY:
        nxt = MIN_DIFFICULTY
    return nxt


def required_bits(height, prev_bits, t_prev, t_prev2):
    """CalculateNextWorkRequired for mainnet; t_prev/t_prev2 are the times of
    blocks height-1 and height-2 (ignored for heights 0-2)."""
    if height == 0:
        return MIN_DIFFICULTY
    timespan = TARGET_SPACING if height <= 2 else max(t_prev - t_prev2, 1)
    return next_difficulty(prev_bits, timespan, False)


def block_subsidy(height, bits):
    """GetBlockSubsidy in satoshis (COIN = 1e8)."""
    halvings = height // 420000
    if halvings >= 64:
        return 0
    return (((bits >> 27) * 100000000) >> 21) >> halvings


class PowError(Exception):
    pass


def end_points(hash_int, shift, adder, engine):
    """PoW::get_end_points; raises PowError where the node returns false."""
    if shift < MIN_SHIFT:
        raise PowError("shift %d < %d" % (shift, MIN_SHIFT))
    if shift > MAX_SHIFT:
        raise PowError("shift %d > %d" % (shift, MAX_SHIFT))
    if hash_int.bit_length() != 256:
        raise PowError("hash is not in [2^255, 2^256)")
    if max(adder.bit_length(), 1) > shift:
        raise PowError("adder >= 2^shift")
    start = (hash_int << shift) + adder
    if not engine.is_probab_prime(start):
        raise PowError("start is not a probable prime")
    return start, engine.next_prime(start)


def check_pow(hash_int, shift, adder, bits, engine):
    """Everything CheckProofOfWork computes, as a dict.  bits may be None."""
    out = {"hash": "%064x" % hash_int, "shift": shift, "adder": str(adder)}
    if bits is not None:
        out["bits"] = str(bits)
    try:
        start, end = end_points(hash_int, shift, adder, engine)
    except PowError as e:
        out.update(reason=str(e), difficulty_u64="0")
        if bits is not None:
            # PoW::difficulty() is 0 here and PoW::valid() is difficulty() >= nBits,
            # so the context-free check accepts nBits = 0.  Only the contextual
            # nBits == GetNextWorkRequired check ("bad-diffbits") rejects that.
            out["valid"] = bits == 0
            if bits == 0:
                out["reason"] += "; PoW::valid() is still true because difficulty 0 >= nBits 0"
        return out
    ld = mpz_log2(start, 64)
    merit = merit_u64(start, end, ld)
    diff = difficulty_u64(start, end, ld)
    out.update(
        gapstart=str(start), gapend=str(end), gaplen=end - start,
        merit_u64=str(merit), merit="%.16g" % (merit / TWO48),
        difficulty_u64=str(diff), difficulty="%.16g" % (diff / TWO48),
        rand_u64=str(rand_u64(start, end)),
    )
    if bits is not None:
        out["target_size"] = target_size(start, bits, ld)
        out["valid"] = diff >= bits
        out["reason"] = "difficulty %d %s nBits %d" % (diff, ">=" if diff >= bits else "<", bits)
    return out


# ------------------------------------------------------------ block header

def read_compact_size(raw, off):
    if off >= len(raw):
        raise ValueError("header truncated at compact size")
    first = raw[off]
    if first < 0xFD:
        return first, off + 1
    width = {0xFD: 2, 0xFE: 4, 0xFF: 8}[first]
    if off + 1 + width > len(raw):
        raise ValueError("header truncated in compact size")
    v = int.from_bytes(raw[off + 1:off + 1 + width], "little")
    if v < {2: 0xFD, 4: 0x10000, 8: 0x100000000}[width]:
        raise ValueError("non-canonical compact size")
    return v, off + 1 + width


def parse_header(raw):
    """Gapcoin block header: Bitcoin's 80-byte layout with a 64-bit nBits,
    followed by uint16 nShift and the length-prefixed little-endian nAdd."""
    if len(raw) < HEADER_PREFIX + 3:
        raise ValueError("header too short (%d bytes)" % len(raw))
    n_add, off = read_compact_size(raw, 86)
    if off + n_add > len(raw):
        raise ValueError("nAdd truncated")
    digest = sha256d(raw[:HEADER_PREFIX])
    return {
        "hash": digest[::-1].hex(),
        "hash_int": int.from_bytes(digest, "little"),
        "version": int.from_bytes(raw[0:4], "little", signed=True),
        "prev": raw[4:36][::-1].hex(),
        "merkle": raw[36:68][::-1].hex(),
        "time": int.from_bytes(raw[68:72], "little"),
        "bits": int.from_bytes(raw[72:80], "little"),
        "nonce": int.from_bytes(raw[80:84], "little"),
        "shift": int.from_bytes(raw[84:86], "little"),
        "nadd_hex": raw[off:off + n_add].hex(),
        "adder": int.from_bytes(raw[off:off + n_add], "little"),
        "trailing_bytes": len(raw) - off - n_add,
    }


def check_header(raw, engine):
    h = parse_header(raw)
    res = check_pow(h["hash_int"], h["shift"], h["adder"], h["bits"], engine)
    for k in ("version", "prev", "merkle", "time", "nonce", "nadd_hex", "trailing_bytes"):
        res[k] = h[k]
    res["bits_difficulty"] = "%.16g" % (h["bits"] / TWO48)
    return res


def _strip_hex(text):
    text = text.strip().strip('"').strip()
    return text[2:] if text[:2].lower() == "0x" else text


def _int_arg(text):
    text = text.strip()
    return int(text[2:], 16) if text[:2].lower() == "0x" else int(text)


def _read_input(arg):
    if arg == "-":
        return sys.stdin.read()
    if os.path.exists(arg):
        with open(arg) as f:
            return f.read()
    return arg


# ---------------------------------------------------------------- commands

def _print(res, as_json, order):
    if as_json:
        print(json.dumps(res, indent=2))
        return
    for key in order:
        if key in res:
            print("%-15s %s" % (key, res[key]))


_HEADER_ORDER = ("engine", "hash", "version", "prev", "merkle", "time", "bits", "bits_difficulty",
                 "nonce", "shift", "adder", "nadd_hex", "trailing_bytes", "gapstart", "gapend",
                 "gaplen", "merit", "merit_u64", "difficulty", "difficulty_u64", "rand_u64",
                 "target_size", "valid", "reason")


def cmd_header(args, engine):
    res = check_header(bytes.fromhex(_strip_hex(_read_input(args.raw))), engine)
    res["engine"] = engine.description
    _print(res, args.json, _HEADER_ORDER)
    return 0 if res.get("valid") else 1


def cmd_pow(args, engine):
    bits = None if args.bits is None else _int_arg(args.bits)
    res = check_pow(int(_strip_hex(args.hash), 16), args.shift, _int_arg(args.adder), bits, engine)
    res["engine"] = engine.description
    _print(res, args.json, _HEADER_ORDER)
    if bits is None:
        return 0 if "gapstart" in res else 1
    return 0 if res.get("valid") else 1


def cmd_next(args, engine):
    bits = _int_arg(args.bits)
    nxt = next_difficulty(bits, args.timespan, args.testnet)
    res = {"bits": str(bits), "timespan": args.timespan, "testnet": args.testnet,
           "next_bits": str(nxt), "next_difficulty": "%.16g" % (nxt / TWO48),
           "change": "%+.16g" % ((nxt - bits) / TWO48)}
    _print(res, args.json, ("bits", "timespan", "testnet", "next_bits", "next_difficulty", "change"))
    return 0


def _chain_worker(item):
    height, raw_hex, engine_name = item
    h = parse_header(bytes.fromhex(raw_hex))
    res = check_pow(h["hash_int"], h["shift"], h["adder"], h["bits"], make_engine(engine_name))
    del h["hash_int"]
    return height, h, res


def _expected_bits(results, i):
    height, h, _ = results[i]
    if height == 0:
        return MIN_DIFFICULTY
    if height is not None and height <= 2:
        if i >= 1 and results[i - 1][0] == height - 1:
            return required_bits(height, results[i - 1][1]["bits"], 0, 0)
        return None
    if i < 2:
        return None
    (h1, p1, _), (h2, p2, _) = results[i - 1], results[i - 2]
    if height is not None and (h1 != height - 1 or h2 != height - 2):
        return None
    return required_bits(3 if height is None else height, p1["bits"], p1["time"], p2["time"])


def cmd_chain(args, engine):
    items = []
    for line in _read_input(args.file).splitlines():
        parts = line.split()
        if not parts or parts[0].startswith("#"):
            continue
        height = int(parts[0]) if len(parts) > 1 else None
        items.append((height, parts[-1], engine.name))
    if args.jobs > 1:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(args.jobs) as pool:
            results = list(pool.map(_chain_worker, items, chunksize=4))
    else:
        results = [_chain_worker(it) for it in items]
    fails = 0
    counts = {"pow": 0, "link": 0, "retarget": 0}
    for i, (height, h, res) in enumerate(results):
        problems = []
        if res.get("valid"):
            counts["pow"] += 1
        else:
            problems.append("pow: " + res.get("reason", "invalid"))
        if i > 0:
            ph, prev_h, _ = results[i - 1]
            if height is None or ph is None or height == ph + 1:
                if h["prev"] == prev_h["hash"]:
                    counts["link"] += 1
                else:
                    problems.append("prev hash %s != %s" % (h["prev"], prev_h["hash"]))
        expect = _expected_bits(results, i)
        if expect is not None:
            if expect == h["bits"]:
                counts["retarget"] += 1
            else:
                problems.append("nBits %d != required %d" % (h["bits"], expect))
        label = height if height is not None else "#%d" % i
        if problems:
            fails += 1
            print("FAIL %s %s: %s" % (label, h["hash"], "; ".join(problems)))
        elif args.verbose:
            print("ok   %s %s gap %s merit %s" % (label, h["hash"], res["gaplen"], res["merit"]))
    print("checked %d headers with %s: pow ok %d, prev-hash links ok %d, retarget ok %d, failures %d"
          % (len(results), engine.description, counts["pow"], counts["link"], counts["retarget"], fails))
    return 1 if fails else 0


def _constants_are_floors():
    from decimal import Decimal, getcontext
    getcontext().prec = 80
    log2e = 1 / Decimal(2).ln()
    return (int(log2e * (1 << 112)) == LOG2E_112 and int(log2e * (1 << 64)) == LOG2E_64
            and int(Decimal(150).ln() * TWO48) == LOG_150_48)


def cmd_selftest(args, engine):
    failures = []
    passed = 0

    def check(name, cond):
        nonlocal passed
        if cond:
            passed += 1
        else:
            failures.append(name)

    t0 = time.time()
    check("constants are floor(log2(e)*2^112), floor(log2(e)*2^64), floor(ln(150)*2^48)",
          _constants_are_floors())
    check("mpz_log2(2^k) is exact", all(mpz_log2(1 << k, 64) == k << 64 for k in (0, 1, 255, 1279)))
    path = args.vectors or os.path.join(os.path.dirname(os.path.abspath(__file__)), "gapcoin_pow_vectors.json")
    with open(path) as f:
        vec = json.load(f)
    for v in vec["log2"]:
        check("log2 %s/%d" % (v["n"], v["accuracy"]), mpz_log2(int(v["n"]), v["accuracy"]) == int(v["log2"]))
    for v in vec["gap_functions"]:
        s, e = int(v["start"]), int(v["end"])
        got = (merit_u64(s, e), rand_u64(s, e), difficulty_u64(s, e), target_size(s, int(v["bits"])))
        want = (int(v["merit_u64"]), int(v["rand_u64"]), int(v["difficulty_u64"]), int(v["target_size"]))
        check("gap functions: %s" % v["name"], got == want)
    for v in vec["next_difficulty"]:
        got = next_difficulty(int(v["bits"]), v["timespan"], v["testnet"])
        check("next_difficulty: %s" % v["name"], got == int(v["next_bits"]))
    for v in vec["headers"]:
        h = parse_header(bytes.fromhex(v["raw"]))
        check("header %d: hash and fields" % v["height"],
              h["hash"] == v["hash"] and h["bits"] == int(v["bits"]) and h["time"] == v["time"]
              and h["shift"] == v["shift"] and h["adder"] == int(v["adder"]))
        res = check_pow(h["hash_int"], h["shift"], h["adder"], h["bits"], engine)
        check("header %d: proof of work" % v["height"],
              res.get("valid") is True and res["gapstart"] == v["gapstart"] and res["gaplen"] == v["gaplen"]
              and res["merit_u64"] == v["merit_u64"] and res["difficulty_u64"] == v["difficulty_u64"]
              and res["target_size"] == v["target_size"])
        check("header %d: subsidy" % v["height"], block_subsidy(v["height"], h["bits"]) == v["subsidy"])
    for v in vec["pow_cases"]:
        res = check_pow(int(v["hash"], 16), v["shift"], int(v["adder"]), int(v["bits"]), engine)
        check("pow case: %s" % v["name"],
              res.get("valid") == v["valid"] and res["difficulty_u64"] == v["difficulty_u64"])
    for v in vec["retarget"]:
        got = required_bits(v["height"], int(v["prev_bits"]), v["t_prev"], v["t_prev2"])
        check("retarget at height %d" % v["height"], got == int(v["bits"]))
    print("selftest with %s: %d passed, %d failed (%.1f s, %s)"
          % (engine.description, passed, len(failures), time.time() - t0, os.path.basename(path)))
    for name in failures:
        print("FAILED:", name)
    return 1 if failures else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--engine", choices=("auto", "gmpy2", "python"), default="auto",
                    help="primality engine (default: gmpy2 if installed)")
    ap.add_argument("--json", action="store_true", help="print results as JSON")
    ap.add_argument("--version", action="version", version="%(prog)s " + __version__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("header", help="check a raw block header (getblockheader HASH false)")
    p.add_argument("raw", help="header hex, a file containing it, or - for stdin")
    p.set_defaults(fn=cmd_header)

    p = sub.add_parser("pow", help="check hash/shift/adder against nBits")
    p.add_argument("--hash", required=True, help="block hash as displayed (big-endian hex)")
    p.add_argument("--shift", required=True, type=int)
    p.add_argument("--adder", required=True, help="decimal, or hex with 0x")
    p.add_argument("--bits", help="exact nBits (decimal or 0x hex); omit to only report the gap")
    p.set_defaults(fn=cmd_pow)

    p = sub.add_parser("next-difficulty", help="PoWUtils::next_difficulty")
    p.add_argument("--bits", required=True, help="nBits of the last block")
    p.add_argument("--timespan", required=True, type=int, help="seconds; the node clamps it to >= 1")
    p.add_argument("--testnet", action="store_true",
                   help="PoWUtils' testnet branch (floor 2^48); Gapcoin Core never takes it, "
                        "every chain uses the 16*2^48 floor")
    p.set_defaults(fn=cmd_next)

    p = sub.add_parser("chain", help="check consecutive raw headers: PoW, prev-hash links, retarget")
    p.add_argument("file", help="lines of 'HEIGHT RAWHEX' or 'RAWHEX', or - for stdin")
    p.add_argument("--jobs", type=int, default=1, help="worker processes")
    p.add_argument("--verbose", action="store_true")
    p.set_defaults(fn=cmd_chain)

    p = sub.add_parser("selftest", help="run the published test vectors")
    p.add_argument("--vectors", help="vectors file (default: gapcoin_pow_vectors.json next to this script)")
    p.set_defaults(fn=cmd_selftest)

    args = ap.parse_args(argv)
    return args.fn(args, make_engine(args.engine))


if __name__ == "__main__":
    sys.exit(main())
