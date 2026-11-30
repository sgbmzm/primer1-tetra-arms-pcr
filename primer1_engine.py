"""
primer1_engine.py
=================

Offline Python port of Primer1 - primer design for tetra-primer ARMS-PCR.

Original program (Java): Primer1, by Xiayi Ke and Andrew Collins,
University of Southampton. Source: https://primer1.soton.ac.uk/primer1_source/
References:
  - Collins A, Ke X. "Primer1: Primer Design Web Service for Tetra-Primer
    ARMS-PCR". The Open Bioinformatics Journal, 2012, 6:55-58.
  - Ye S, Dhillon S, Ke X, Collins AR, Day INM. "An efficient procedure for
    genotyping single nucleotide polymorphisms". Nucleic Acids Research,
    2001, 29(17):E88.

This is a line-by-line translation whose goal is to produce output that is
identical, character for character, to the original Java program
(doPrimer.java). Quirks of the original are intentionally preserved, for
example:
  * the complementarity scoring treats C-G as a mismatch (only A-T, T-A and
    G-C score +1), and its "shift" loop always compares from position 0;
  * Java integer division and (int) truncation are reproduced exactly;
  * the four worker threads and their one-slot hand-off "Locks" are kept,
    because the order in which candidates are produced depends on that
    hand-off protocol.

Usage as a library:
    from primer1_engine import run_primer1
    text = run_primer1(sequence, snp_position, allele1, allele2)

Usage from the command line (same 22 inputs as the web server, in order):
    python primer1_engine.py "<seq> 501 A G 28 30 26 200 300 100 2 1.5 65 80 50 80 20 8 3 50 50 10"
"""

import math
import sys
import threading

INPUT_COUNT = 22

# Default parameters (same order/meaning as the Primer1 web form)
DEFAULTS = dict(
    opt_primer_size=28, max_primer_size=30, min_primer_size=26,
    opt_product_size=200, max_product_size=300, min_product_size=50,
    max_size_dif=1.5, min_size_dif=1.1,
    opt_tm=65, max_tm=80, min_tm=50,
    max_gc=80, min_gc=10,
    max_compl=8.0, max_3compl=3.0,
    salt_mM=50, primer_nM=50,
    num_outputs=10,
)


# --------------------------------------------------------------------------
# Java-compatibility helpers
# --------------------------------------------------------------------------
class JavaException(Exception):
    """Raised where the Java original would throw a runtime exception."""


def jdiv(a, b):
    """Java int division (truncates toward zero)."""
    if b == 0:
        raise JavaException("java.lang.ArithmeticException: / by zero")
    q = abs(a) // abs(b)
    return q if (a >= 0) == (b >= 0) else -q


def jint(x):
    """Java (int) cast of a double."""
    if x != x:  # NaN
        return 0
    if x >= 2147483647:
        return 2147483647
    if x <= -2147483648:
        return -2147483648
    return int(x)


def jlog(x):
    """Java Math.log semantics for non-positive input."""
    if x > 0:
        return math.log(x)
    if x == 0:
        return float("-inf")
    return float("nan")


def jfdiv(a, b):
    """Java double division (no exception on zero)."""
    try:
        return a / b
    except ZeroDivisionError:
        if a != a or a == 0:
            return float("nan")
        return float("inf") if (a > 0) == (math.copysign(1, b) > 0) else float("-inf")


def jsub(s, a, b=None):
    """Java String.substring with bounds checking."""
    if b is None:
        b = len(s)
    if a < 0 or b > len(s) or a > b:
        raise JavaException(
            "java.lang.StringIndexOutOfBoundsException: begin %d, end %d, length %d"
            % (a, b, len(s)))
    return s[a:b]


def jchar(s, i):
    """Java String.charAt with bounds checking."""
    if i < 0 or i >= len(s):
        raise JavaException(
            "java.lang.StringIndexOutOfBoundsException: index %d, length %d" % (i, len(s)))
    return s[i]


def calc_tm(base_list, primerconc, saltconc):
    """Melting temperature exactly as in the Java code."""
    delta_H = base_list.delta_H * -1000.0
    delta_S = base_list.delta_S * -1.0
    return jint(jfdiv(delta_H, (delta_S + 1.987 * jlog(primerconc / 4000000000.0)))
                - 273.15 + jfdiv(16.6 * jlog(saltconc / 1000.0), jlog(10)))


# --------------------------------------------------------------------------
# One-slot hand-off channel (Lock1_2, Lock2_3, ... Lock5 in Java)
# --------------------------------------------------------------------------
class Slot:
    def __init__(self, stop_event):
        self._cond = threading.Condition()
        self._value = None
        self._available = False
        self._stop = stop_event

    def get(self):
        with self._cond:
            while not self._available:
                if self._stop.is_set():
                    raise SystemExit
                self._cond.wait(0.2)
            self._available = False
            self._cond.notify_all()
            return self._value

    def put(self, value):
        with self._cond:
            while self._available:
                if self._stop.is_set():
                    raise SystemExit
                self._cond.wait(0.2)
            self._value = value
            self._available = True
            self._cond.notify_all()


# --------------------------------------------------------------------------
# baseList.java - nearest-neighbour thermodynamics (Rychlik et al. 1990)
# --------------------------------------------------------------------------
_H = {
    "AA": 9.1, "AC": 6.5, "AG": 7.8, "AT": 8.6, "AN": 8.0,
    "CA": 5.8, "CC": 11.0, "CG": 11.9, "CT": 7.8, "CN": 9.1,
    "GA": 5.6, "GC": 11.1, "GG": 11.0, "GT": 6.5, "GN": 8.5,
    "TA": 6.0, "TC": 5.6, "TG": 5.8, "TT": 9.1, "TN": 6.6,
    "NA": 6.6, "NC": 8.5, "NG": 9.1, "NT": 8.0, "NN": 8.0,
}
_S = {
    "AA": 24.0, "AC": 17.3, "AG": 20.8, "AT": 23.9, "AN": 21.5,
    "CA": 12.9, "CC": 26.6, "CG": 27.8, "CT": 20.8, "CN": 22.0,
    "GA": 13.5, "GC": 26.7, "GG": 26.6, "GT": 17.3, "GN": 21.0,
    "TA": 16.9, "TC": 13.5, "TG": 12.9, "TT": 24.0, "TN": 16.8,
    "NA": 16.8, "NC": 21.0, "NG": 22.0, "NT": 21.5, "NN": 20.3,
}


class BaseList:
    def __init__(self):
        self.num = 0
        self.num_GC = 0
        self.delta_H = 0.0
        self.delta_S = 0.0
        self._last = None

    def append(self, c):
        self.num += 1
        if c == "G" or c == "C":
            self.num_GC += 1
        if self._last is not None:
            pair = self._last + c
            self.delta_H += _H.get(pair, 0.0)
            self.delta_S += _S.get(pair, 0.0)
        else:
            self.delta_H = 0.0
            self.delta_S = 10.8
        self._last = c


def make_baselist(primer, primersize):
    bl = BaseList()
    for i in range(primersize):
        bl.append(jchar(primer, i))
    return bl


def gc_percent(bl):
    return float(jdiv(bl.num_GC * 100, bl.num))


# --------------------------------------------------------------------------
# checkPrimer.java - complementarity scores
# --------------------------------------------------------------------------
def _evaluate(c1, c2):
    if c1 == "A" and c2 == "T":
        return 1.00
    if c1 == "T" and c2 == "A":
        return 1.00
    if c1 == "G" and c2 == "C":
        return 1.00
    if c1 == "-" and c2 == "-":
        return 0.00
    if c1 == "-" or c2 == "-":
        return -2.00
    if c1 == "N" or c2 == "N":
        return -1.00
    return -0.25


def _getval(s1, s2):
    # In the Java code the inner loop always restarts at p1 = 0 and p2 = 0,
    # so every "shift" gives the same value. Reproduced here directly.
    len1, len2 = len(s1), len(s2)
    if len1 > len2:
        s1, s2 = s2, s1
        len1, len2 = len2, len1
    if len2 <= 0:
        return -100.0
    val = 0.0
    n = min(len1, len2)
    for i in range(n):
        val += _evaluate(s1[i], s2[i])
    return val if val > -100.0 else -100.0


def _half_index(n):
    return jdiv(n, 2) if n % 2 == 0 else jdiv(n, 2) + 1


def evalself(s):
    return _getval(s, s[::-1])


def eval3self(s):
    s1 = s[_half_index(len(s)):]
    return _getval(s1, s1[::-1])


def evalbtw(s1, s2):
    return _getval(s1, s2[::-1])


def eval3btw(s1, s2):
    s1a = s1[_half_index(len(s1)):]
    s2a = s2[_half_index(len(s2)):]
    return _getval(s1a, s2a[::-1])


# --------------------------------------------------------------------------
# designPrimer.java - deliberate mismatch at the 3rd base from the 3' end
# --------------------------------------------------------------------------
_COMP = {"A": "T", "T": "A", "G": "C", "C": "G"}


def _getmismatch(s, ch):
    p1 = len(s) - 1
    p2 = p1 - 2
    c1 = jchar(s, p1)
    c2 = jchar(s, p2)
    c2 = _COMP.get(c2, c2)

    if ((c1 == "A" and ch == "G") or (c1 == "G" and ch == "A") or
            (c1 == "C" and ch == "T") or (c1 == "T" and ch == "C") or
            (c1 == "T" and ch == "T")):          # strong -> weak
        return {"A": "C", "G": "T", "C": "A", "T": "G"}.get(c2, "?")
    elif ((c1 == "A" and ch == "A") or (c1 == "C" and ch == "C") or
          (c1 == "G" and ch == "G")):            # medium -> medium
        return {"A": "A", "G": "G", "C": "C", "T": "T"}.get(c2, "?")
    elif ((c1 == "C" and ch == "A") or (c1 == "A" and ch == "C") or
          (c1 == "G" and ch == "T") or (c1 == "T" and ch == "G")):  # weak -> strong
        return {"A": "G", "G": "A", "C": "T", "T": "C"}.get(c2, "?")
    return "?"


def getforward_allele1(s, ch):
    """designPrimer.getforward(String s, char ch)"""
    if len(s) < 3:
        return "Wrong"
    p = len(s) - 3
    ch1 = _COMP.get(ch, " ")
    ch2 = _getmismatch(s, ch1)
    return jsub(s, 0, p) + ch2 + jsub(s, p + 1)


def getforward_allele2(ch, s):
    """designPrimer.getforward(char ch, String s)"""
    if len(s) < 3:
        return "Wrong"
    p = len(s) - 1
    ch1 = jchar(s, p)
    s1 = jsub(s, 0, p) + ch
    return getforward_allele1(s1, ch1)


def getreverse_allele1(s, ch):
    """designPrimer.getreverse(String s, char ch)"""
    n = len(s)
    if n < 3:
        return "Wrong"
    ch1 = jchar(s, 0)
    s1 = ch + jsub(s, 1)
    s2 = s1[::-1]
    s3 = "".join({"A": "T", "T": "A", "G": "C", "C": "G", "N": "N"}.get(c, "") for c in s2)
    ch2 = _getmismatch(s3, ch1)
    p = n - 3
    return jsub(s3, 0, p) + ch2 + jsub(s3, p + 1)


def getreverse_allele2(ch, s):
    """designPrimer.getreverse(char ch, String s)"""
    if len(s) < 3:
        return "Wrong"
    ch1 = jchar(s, 0)
    s1 = ch + jsub(s, 1)
    return getreverse_allele1(s1, ch1)


def getreverse_outer(s):
    """designPrimer.getreverse(String s)"""
    s1 = "".join({"A": "T", "T": "A", "G": "C", "C": "G", "N": "N"}.get(c, "") for c in s)
    return s1[::-1]


# --------------------------------------------------------------------------
# primerPairList.java
# --------------------------------------------------------------------------
class PrimerEntry:
    __slots__ = ("entry", "tm", "end5", "end3", "flag")

    def __init__(self, entry, tm, end5=0, end3=0, flag=0):
        self.entry, self.tm, self.end5, self.end3, self.flag = entry, tm, end5, end3, flag


class PrimerPairEntry:
    def __init__(self, p1, p2, opt_tm):
        self.pn1, self.pn2 = p1, p2
        self.difTm = abs(p1.tm - p2.tm)
        self.meanTm = float(jdiv(p1.tm + p2.tm, 2))
        self.disTm = (opt_tm - self.meanTm) if opt_tm > self.meanTm else (self.meanTm - opt_tm)


class PrimerPairList:
    def __init__(self):
        self.items = []

    def insert(self, ppn):
        if not self.items:
            self.items.append(ppn)
            return
        for idx in range(len(self.items) - 1, -1, -1):
            temp = self.items[idx]
            if (ppn.difTm > temp.difTm) or (ppn.difTm == temp.difTm and ppn.disTm >= temp.disTm):
                self.items.insert(idx + 1, ppn)
                return
        self.items.insert(0, ppn)

    def get(self):
        return self.items.pop(0)

    def empty(self):
        return not self.items


# --------------------------------------------------------------------------
# Primer size / product size iteration order (shared by all four threads)
# --------------------------------------------------------------------------
def _next_size(options, count, opt, mn, mx, prev):
    if count == options:
        size = opt
    elif (options - count) % 2 == 0:
        size = opt - jdiv(options - count, 2)
    else:
        size = opt + jdiv(options - count, 2) + 1
    if size < mn:
        size = prev + 1
    elif size > mx:
        size = prev - 1
    return size


# --------------------------------------------------------------------------
# The engine
# --------------------------------------------------------------------------
class _Primer1Run:
    def __init__(self, p, out):
        self.p = p
        self.out = out
        self.stop = threading.Event()
        self.l1_2 = Slot(self.stop)
        self.l2_3 = Slot(self.stop)
        self.l3_2 = Slot(self.stop)
        self.l3_4 = Slot(self.stop)
        self.l4_3 = Slot(self.stop)
        self.l5 = Slot(self.stop)
        self.errors = []

    def println(self, s=""):
        self.out.append(s + "\n")

    # ---------------- innerForward.java ----------------
    def inner_forward(self):
        p = self.p
        countout = 0
        gcOK = tmOK = valselfOK = val3selfOK = False
        options = p["maxprimersize"] - p["minprimersize"] + 1
        count = options
        prevsize = 0
        OK = False
        while count != 0:
            primersize = _next_size(options, count, p["optprimersize"],
                                    p["minprimersize"], p["maxprimersize"], prevsize)
            if primersize < p["minprimersize"] or primersize > p["maxprimersize"]:
                break
            prevsize = primersize
            p1 = p["snploc"] - primersize
            p2 = p["snploc"]
            s1 = jsub(p["seq"], p1, p2)
            forward = ""
            number = 4
            while number != 0:
                isAllele1 = False
                if number == 4:
                    isAllele1 = True
                    forward = getforward_allele1(s1, jchar(p["allele2"], 0))
                elif number == 3:
                    isAllele1 = True
                    forward = ""      # designPrimer.also_T is never true
                elif number == 2:
                    forward = getforward_allele2(jchar(p["allele2"], 0), s1)
                elif number == 1:
                    forward = ""
                if len(forward) != 0:
                    bl = make_baselist(forward, primersize)
                    gc = gc_percent(bl)
                    if p["minprimergc"] <= gc <= p["maxprimergc"]:
                        gcOK = True
                        tm = calc_tm(bl, p["primerconc"], p["saltconc"])
                        if p["minprimerTm"] <= tm <= p["maxprimerTm"]:
                            OK = True
                            tmOK = True
                        else:
                            OK = False
                    else:
                        OK = False
                    if OK:
                        valself = evalself(forward)
                        if valself <= p["maxprimercom"]:
                            valselfOK = True
                            val3self = eval3self(forward)
                            if val3self <= p["maxprimer3com"]:
                                val3selfOK = True
                                OK = True
                            else:
                                OK = False
                        else:
                            OK = False
                    if OK:
                        flag = "1" if isAllele1 else "2"
                        self.l1_2.put("%s %d %s %d" % (flag, p1 + 1, forward, tm))
                        countout += 1
                number -= 1
            count -= 1

        if countout == 0:
            self.println("No appropriate inner forward primers found")
            if not gcOK:
                self.println("Please reset GC content range")
            elif not tmOK:
                self.println("Please reset Tm or GC content inputs")
            elif not valselfOK and not val3selfOK:
                self.println("Please reset complementarity inputs and/or")
                self.println("reset the Tm or GC content inputs")
            elif not valselfOK:
                self.println("Please reset the Maximum complementarity inputs")
                self.println("and/or reset the Tm or GC content inputs")
            elif not val3selfOK:
                self.println("Please reset the 3' Maximum complementarity inputs")
                self.println("and/or reset other inputs like Tm inputs")
            self.println("Program abort")
        self.l1_2.put("finish")

    # ---------------- innerReverse.java ----------------
    def inner_reverse(self):
        p = self.p
        stopcount = 0
        countout = 0
        inforwardOK = gcOK = tmOK = valOK = val3OK = False
        ppl = PrimerPairList()
        while True:
            inString = self.l1_2.get()
            if inString.lower() == "finish":
                break
            tok = inString.split()
            isAllele1 = int(tok[0])
            inforward5 = int(tok[1])
            inforward = tok[2]
            inforwardTm = int(tok[3])
            inforwardOK = True

            options = p["maxprimersize"] - p["minprimersize"] + 1
            count = options
            prevsize = 0
            OK = False
            while count != 0:
                primersize = _next_size(options, count, p["optprimersize"],
                                        p["minprimersize"], p["maxprimersize"], prevsize)
                if primersize < p["minprimersize"] or primersize > p["maxprimersize"]:
                    break
                prevsize = primersize
                p1 = p["snploc"] - 1
                p2 = p["snploc"] + primersize - 1
                s1 = jsub(p["seq"], p1, p2)
                reverse = ""
                number = 2
                while number != 0:
                    if number == 2:
                        if isAllele1 == 1:
                            reverse = getreverse_allele1(s1, jchar(p["allele2"], 0))
                        else:
                            reverse = getreverse_allele2(jchar(p["allele2"], 0), s1)
                    elif number == 1:
                        reverse = ""   # also_T never true
                    if len(reverse) != 0:
                        bl = make_baselist(reverse, primersize)
                        gc = gc_percent(bl)
                        if p["minprimergc"] <= gc <= p["maxprimergc"]:
                            gcOK = True
                            tm = calc_tm(bl, p["primerconc"], p["saltconc"])
                            if tm <= p["maxprimerTm"] and tm >= p["minprimerTm"]:
                                tmOK = True
                                OK = True
                            else:
                                OK = False
                        else:
                            OK = False
                        if OK:
                            OK = False
                            if evalself(reverse) <= p["maxprimercom"]:
                                if eval3self(reverse) <= p["maxprimer3com"]:
                                    if evalbtw(inforward, reverse) <= p["maxprimercom"]:
                                        valOK = True
                                        if eval3btw(inforward, reverse) <= p["maxprimer3com"]:
                                            val3OK = True
                                            OK = True
                        if OK:
                            e1 = PrimerEntry(inforward, inforwardTm, inforward5, p["snploc"], isAllele1)
                            e2 = PrimerEntry(reverse, tm, p2, p["snploc"], isAllele1)
                            ppl.insert(PrimerPairEntry(e1, e2, p["optprimerTm"]))
                            countout += 1
                    number -= 1
                count -= 1

        while not ppl.empty():
            pe = ppl.get()
            e1, e2 = pe.pn1, pe.pn2
            self.l2_3.put("%d %d %s %d %d %s %d" % (e1.flag, e1.end5, e1.entry, e1.tm,
                                                     e2.end5, e2.entry, e2.tm))
            self.l4_3.put(stopcount)
            stopcount = self.l3_2.get()
            if stopcount == p["numoutput"]:
                break

        if countout == 0 and inforwardOK:
            self.println("No appropriate inner reverse primers found")
            if not gcOK:
                self.println("Please reset GC content range")
            elif not tmOK:
                self.println("Please reset Tm or GC content inputs")
            elif not valOK and not val3OK:
                self.println("Please reset complementarity inputs and/or")
                self.println("reset the Tm or GC content inputs")
            elif not valOK:
                self.println("Please reset the Maximum complementarity inputs")
                self.println("and/or reset the Tm or GC content inputs")
            elif not val3OK:
                self.println("Please reset the 3' Maximum complementarity inputs")
                self.println("and/or reset other inputs like Tm inputs")
            self.println("Program abort")
        self.l2_3.put("finish")

    # ---------------- outerReverse.java ----------------
    def outer_reverse(self):
        p = self.p
        seq = p["seq"]
        snploc = p["snploc"]
        numoutput = p["numoutput"]
        countout = 0
        countoutthis = 0
        stopcount = 0
        innerOK = gcOK = tmOK = valOK = val3OK = False
        lastloopOK = False
        while True:
            inString = self.l2_3.get()
            if inString.lower() == "finish":
                if countout == 0 and innerOK:
                    self.println("No appropriate outer reverse primers found")
                    self.println("The product size range or size difference may limit the choice")
                    if not gcOK:
                        self.println("Or GC content range too restrictive")
                    elif not tmOK:
                        self.println("Or Tm or GC content inputs too restrictive")
                    elif not valOK and not val3OK:
                        self.println("Or complementarity inputs and/or other inputs too restrictive")
                    elif not valOK:
                        self.println("Or maximum complementarity and/or other inputs too restrictive")
                    elif not val3OK:
                        self.println("Or 3' maximum complementarity and/or other inputs too restrictive")
                    self.println("Program abort")
                self.l3_4.put("finish")
                return
            innerOK = True
            tok = inString.split()
            inforward = tok[2]
            inforwardTm = int(tok[3])
            inreverse = tok[5]
            inreverseTm = int(tok[6])

            options1 = p["maxprimersize"] - p["minprimersize"] + 1
            count1 = options1
            prevprimsize = 0
            OK = False
            while count1 != 0:
                if stopcount == numoutput:
                    break
                primersize = _next_size(options1, count1, p["optprimersize"],
                                        p["minprimersize"], p["maxprimersize"], prevprimsize)
                if primersize < p["minprimersize"] or primersize > p["maxprimersize"]:
                    break
                prevprimsize = primersize

                options2 = p["maxproductsize"] - p["minproductsize"]
                lim = len(seq) - snploc - p["minproductsize"] + len(inforward)
                if options2 > lim:
                    options2 = lim
                count2 = options2
                prevprodsize = 0
                while count2 != 0:
                    stopcount = self.l4_3.get()
                    if stopcount == numoutput:
                        self.l3_2.put(numoutput)
                        break
                    productsize = _next_size(options2, count2, p["optproductsize"],
                                             p["minproductsize"], p["maxproductsize"], prevprodsize)
                    if (productsize < p["minproductsize"] or productsize > p["maxproductsize"]
                            or len(seq) <= snploc + productsize - len(inforward) + 1):
                        count2 -= 1
                        if count1 != 1:
                            self.l4_3.put(stopcount)
                        break
                    prevprodsize = productsize

                    p1 = snploc + productsize - len(inforward) - 1
                    p2 = p1 - primersize
                    tempstr = jsub(seq, p2, p1)
                    outreverse = getreverse_outer(tempstr)
                    bl = make_baselist(outreverse, primersize)
                    gc = gc_percent(bl)
                    tm = 0
                    if p["minprimergc"] <= gc <= p["maxprimergc"]:
                        gcOK = True
                        tm = calc_tm(bl, p["primerconc"], p["saltconc"])
                        if tm == jdiv(inforwardTm + inreverseTm, 2):
                            tmOK = True
                            OK = True
                        else:
                            OK = False
                    else:
                        OK = False
                    if OK:
                        OK = False
                        if evalself(outreverse) <= p["maxprimercom"]:
                            if eval3self(outreverse) <= p["maxprimer3com"]:
                                if evalbtw(inforward, outreverse) <= p["maxprimercom"]:
                                    if eval3btw(inforward, outreverse) <= p["maxprimer3com"]:
                                        if evalbtw(inreverse, outreverse) <= p["maxprimercom"]:
                                            valOK = True
                                            if eval3btw(inreverse, outreverse) <= p["maxprimer3com"]:
                                                val3OK = True
                                                OK = True
                    if OK:
                        self.l3_4.put("%s %d %s %d %d %d" % (inString, p1, outreverse, p2 + 1,
                                                           tm, productsize))
                        countout += 1
                        countoutthis += 1
                        lastloopOK = (count2 == 1 and count1 == 1)
                    else:
                        if not (count2 == 1 and count1 == 1):
                            self.l4_3.put(stopcount)
                    count2 -= 1
                count1 -= 1

            if countoutthis == 0:
                self.l3_2.put(stopcount)
            else:
                countoutthis = 0
                if stopcount < numoutput:
                    if lastloopOK:
                        stopcount = self.l4_3.get()
                    self.l3_2.put(stopcount)

    # ---------------- outerForward.java ----------------
    def outer_forward(self):
        p = self.p
        seq = p["seq"]
        snploc = p["snploc"]
        numoutput = p["numoutput"]
        allele1, allele2 = p["allele1"], p["allele2"]
        beforeOK = gcOK = tmOK = valOK = val3OK = False
        OK = False
        countoutput = 0
        while True:
            inString = self.l3_4.get()
            if inString.lower() == "finish":
                if countoutput == 0 and beforeOK:
                    self.println("No appropriate outer forward primers found")
                    self.println("The product size range or size difference may limit the choice")
                    if not gcOK:
                        self.println("Or GC content range too restrictive")
                    elif not tmOK:
                        self.println("Or Tm or GC content inputs too restrictive")
                    elif not valOK and not val3OK:
                        self.println("Or complementarity inputs and/or other inputs too restrictive")
                    elif not valOK:
                        self.println("Or maximum complementarity and/or other inputs too restrictive")
                    elif not val3OK:
                        self.println("Or 3' maximum complementarity and/or other inputs too restrictive")
                    self.println("Program abort")
                elif countoutput < numoutput and beforeOK:
                    self.println("\nOnly %d outputs found" % countoutput)
                elif countoutput == numoutput:
                    self.println("\nCompleted")
                self.l5.put("finish")
                return

            beforeOK = True
            tok = inString.split()
            isAllele = tok[0]
            inforward5 = tok[1]
            inforward = tok[2]
            inforwardTm = int(tok[3])
            inreverse5 = tok[4]
            inreverse = tok[5]
            inreverseTm = int(tok[6])
            outreverse5 = tok[7]
            outreverse = tok[8]
            outreverse3 = tok[9]
            outreverseTm = int(tok[10])
            firstproductsize = int(tok[11])

            options1 = p["maxprimersize"] - p["minprimersize"] + 1
            count1 = options1
            prevprimsize = 0
            while count1 != 0:
                if countoutput == numoutput:
                    break
                primersize = _next_size(options1, count1, p["optprimersize"],
                                        p["minprimersize"], p["maxprimersize"], prevprimsize)
                if primersize < p["minprimersize"] or primersize > p["maxprimersize"]:
                    break
                prevprimsize = primersize

                options2 = p["maxproductsize"] - p["minproductsize"]
                lim = snploc - p["minproductsize"] + len(inreverse) - 1
                if options2 > lim:
                    options2 = lim
                count2 = options2
                prevprodsize = 0

                maxlongsize = jint(firstproductsize * p["maxsizedif"])
                minlongsize = jint(firstproductsize * p["minsizedif"])
                maxshortsize = jint(jfdiv(firstproductsize, p["minsizedif"]))
                minshortsize = jint(jfdiv(firstproductsize, p["maxsizedif"]))

                while count2 != 0:
                    if countoutput == numoutput:
                        self.l4_3.put(numoutput)
                        break
                    if count2 == options2:
                        productsize = minlongsize
                    elif options2 - count2 == 1:
                        productsize = maxshortsize
                    elif (options2 - count2) % 2 == 0:
                        productsize = minlongsize + jdiv(options2 - count2, 2)
                    else:
                        productsize = maxshortsize - jdiv(options2 - count2, 2)

                    if productsize < minshortsize:
                        productsize = prevprodsize + 1
                    elif productsize > maxlongsize:
                        productsize = prevprodsize - 1
                    if productsize < minshortsize or productsize > maxlongsize:
                        break
                    if productsize < p["minproductsize"] or productsize > p["maxproductsize"]:
                        break
                    if snploc <= productsize - len(inreverse) + 1:
                        break
                    prevprodsize = productsize

                    p1 = snploc - productsize + len(inreverse) - 1
                    p2 = p1 + primersize
                    outforward = jsub(seq, p1, p2)
                    bl = make_baselist(outforward, primersize)
                    gc = gc_percent(bl)
                    tm = 0
                    if p["minprimergc"] <= gc <= p["maxprimergc"]:
                        gcOK = True
                        tm = calc_tm(bl, p["primerconc"], p["saltconc"])
                        if tm == jdiv(inforwardTm + inreverseTm, 2):
                            tmOK = True
                            OK = True
                        else:
                            OK = False
                    else:
                        OK = False
                    if OK:
                        OK = False
                        if (evalself(outforward) <= p["maxprimercom"]
                                and eval3self(outforward) <= p["maxprimer3com"]
                                and evalbtw(inforward, outforward) <= p["maxprimercom"]
                                and eval3btw(inforward, outforward) <= p["maxprimer3com"]
                                and evalbtw(inreverse, outforward) <= p["maxprimercom"]
                                and eval3btw(inreverse, outforward) <= p["maxprimer3com"]
                                and evalbtw(outforward, outreverse) <= p["maxprimercom"]):
                            valOK = True
                            if eval3btw(outforward, outreverse) <= p["maxprimer3com"]:
                                val3OK = True
                                OK = True

                    if OK:
                        line1 = "Forward inner primer (" + allele1 + " allele):"
                        line2 = "%s %s %d" % (inforward5, inforward, snploc)
                        line3 = "%s %s %d" % (inreverse5, inreverse, snploc)
                        line4 = "%d %s %d" % (p1 + 1, outforward, p2)
                        line5 = "%s %s %s" % (outreverse5, outreverse, outreverse3)
                        line6 = "Melting temperature"
                        len1 = len(line1)
                        paddinglen = 16
                        padding = " " * len1
                        half6 = jdiv(len(line6), 2)
                        pad1 = paddinglen - (len(line2) - len1) + half6 - 1
                        pad2 = paddinglen - (len(line3) - len1) + half6 - 1
                        pad3 = paddinglen - (len(line4) - len1) + half6 - 1
                        pad4 = paddinglen - (len(line5) - len1) + half6 - 1

                        self.println("******************************OUTPUT %d******************************"
                                     % (countoutput + 1))
                        if isAllele == "1":
                            self.println(line1 + jsub(padding, 0, paddinglen) + line6)
                        else:
                            self.println("Forward inner primer (" + allele2 + " allele):"
                                         + jsub(padding, 0, paddinglen) + line6)
                        self.println(line2 + jsub(padding, 0, pad1) + str(inforwardTm))
                        self.println("")
                        if isAllele == "1":
                            self.println("Reverse inner primer (" + allele2 + " allele):")
                        else:
                            self.println("Reverse inner primer (" + allele1 + " allele):")
                        self.println(line3 + jsub(padding, 0, pad2) + str(inreverseTm))
                        self.println("")
                        self.println("Forward outer primer (5' - 3'):")
                        self.println(line4 + jsub(padding, 0, pad3) + str(tm))
                        self.println("")
                        self.println("Reverse outer primer (5' - 3'):")
                        self.println(line5 + jsub(padding, 0, pad4) + str(outreverseTm))
                        self.println("")
                        if isAllele == "1":
                            self.println("Product size for %s allele: %d" % (allele1, firstproductsize))
                            self.println("Product size for %s allele: %d" % (allele2, productsize))
                        else:
                            self.println("Product size for %s allele: %d" % (allele2, firstproductsize))
                            self.println("Product size for %s allele: %d" % (allele1, productsize))
                        self.println("Product size of two outer primers: %d" % (int(outreverse5) - p1))
                        self.println("")
                        countoutput += 1
                    count2 -= 1
                count1 -= 1

            if countoutput < numoutput:
                self.l4_3.put(countoutput)

    # ---------------- run all four "threads" ----------------
    def _wrap(self, fn):
        def runner():
            try:
                fn()
            except SystemExit:
                pass
            except Exception as e:  # mirrors a Java thread dying with an exception
                self.errors.append("%s: %s" % (fn.__name__, e))
        return runner

    def run(self, timeout):
        threads = [threading.Thread(target=self._wrap(f), daemon=True)
                   for f in (self.inner_forward, self.inner_reverse,
                             self.outer_reverse, self.outer_forward)]
        for t in threads:
            t.start()
        finished = threading.Event()

        def waiter():
            try:
                self.l5.get()
                finished.set()
            except SystemExit:
                pass
        w = threading.Thread(target=waiter, daemon=True)
        w.start()
        finished.wait(timeout)
        completed = finished.is_set()
        self.stop.set()
        for t in threads + [w]:
            t.join(1.0)
        return completed


# --------------------------------------------------------------------------
# doPrimer.java - input parsing and validation
# --------------------------------------------------------------------------
_TO_N = set("*-RKHDYSBMWV")


def _clean_sequence(token):
    out = []
    for c in token.upper():
        if c in _TO_N:
            out.append("N")
        elif c in "ACGTN":
            out.append(c)
    return "".join(out)


def _java_int(tok):
    try:
        s = tok.strip()
        if not s or not (s.lstrip("+-").isdigit()):
            raise ValueError
        return int(s)
    except ValueError:
        raise JavaException('java.lang.NumberFormatException: For input string: "%s"' % tok)


def _java_double(tok):
    try:
        return float(tok)
    except ValueError:
        raise JavaException('java.lang.NumberFormatException: For input string: "%s"' % tok)


def run_primer1_string(input_string, timeout=120.0, return_status=False):
    """
    Run Primer1 with exactly the same single input string the Java program
    receives as args[0] (22 whitespace-separated tokens).
    Returns the text the Java program would print to standard output.
    """
    out = []

    def println(s=""):
        out.append(s + "\n")

    def done(ok=True, errors=None):
        text = "".join(out)
        if return_status:
            return text, ok, (errors or [])
        return text

    tokens = input_string.split()
    if len(tokens) != INPUT_COUNT:
        println("Only %d out of %d inputs - Abort!" % (len(tokens), INPUT_COUNT))
        return done()

    seq = _clean_sequence(tokens[0])
    try:
        snploc = _java_int(tokens[1])
        allele1 = tokens[2].upper()
        allele2 = tokens[3].upper()
        optprimersize = _java_int(tokens[4])
        maxprimersize = _java_int(tokens[5])
        minprimersize = _java_int(tokens[6])
        optproductsize = _java_int(tokens[7])
        maxproductsize = _java_int(tokens[8])
        minproductsize = _java_int(tokens[9])
        maxsizedif = _java_double(tokens[10])
        minsizedif = _java_double(tokens[11])
        optprimerTm = _java_int(tokens[12])
        maxprimerTm = _java_int(tokens[13])
        minprimerTm = _java_int(tokens[14])
        maxprimergc = _java_double(tokens[15])
        minprimergc = _java_double(tokens[16])
        maxprimercom = _java_double(tokens[17])
        maxprimer3com = _java_double(tokens[18])
        saltconc = _java_double(tokens[19])
        primerconc = _java_double(tokens[20])
        numoutput = _java_int(tokens[21])
    except JavaException as e:
        # Java prints the exception to stderr, nothing to stdout
        return done(False, [str(e)])

    try:
        if snploc >= len(seq):
            println("SNP position outside of input sequence - Abort"); return done()
        elif snploc < minprimersize:
            println("Sequence before the SNP too short to design a primer"); return done()
        elif snploc < minproductsize - maxprimersize:
            println("Product size between forward outer and reverse inner primers")
            println("would have to be shorter than input minimum product size"); return done()
        elif snploc > len(seq) - minprimersize:
            println("Sequence after the SNP too short to design a primer"); return done()
        elif len(seq) - snploc < minproductsize - maxprimersize:
            println("Product size between forward inner and reverse outer primers")
            println("would have to be shorter than input minimum product size"); return done()
        elif allele1[0] not in "AGTC":
            println("Undefined SNP allele input!")
            println("Allele 1 is " + allele1); return done()
        elif allele2[0] not in "AGTC":
            println("Undefined SNP allele input!")
            println("Allele 2 is " + allele2); return done()
        elif allele1[0] != jchar(seq, snploc - 1):
            println("Allele 1 not agree with allele in input sequence")
            println("Allele in sequence is " + seq[snploc - 1])
            println("Allele 1 is " + allele1); return done()
        elif allele1[0] == allele2[0]:
            println("The same allele in allele inputs!")
            println("Allele 1 is " + allele1)
            println("Allele 2 is " + allele2); return done()
        elif maxprimersize < minprimersize:
            println("Maximum primer size shorter than minimum size in input!"); return done()
        elif maxprimersize < optprimersize:
            println("Maximum primer size shorter than optimum size in input!"); return done()
        elif minprimersize > optprimersize:
            println("Minimum primer size longer than optimum size in input!"); return done()
        elif maxproductsize < minproductsize:
            println("Maximum product size shorter than minimum size in input!"); return done()
        elif maxproductsize < optproductsize:
            println("Maximum product size shorter than optimum size in input!"); return done()
        elif minproductsize > optproductsize:
            println("Minimum product size longer than optimum size in input!"); return done()
        elif maxsizedif <= 1:
            println("The maximum relative size difference with values > 1 are expected!"); return done()
        elif minsizedif <= 1:
            println("The minimum relative size difference with values > 1 are expected!"); return done()
        elif minsizedif > maxsizedif:
            println("Minimum product size difference larger than maximum difference in input!"); return done()
        elif maxprimerTm < minprimerTm:
            println("Maximum primer Tm lower than minimum Tm in input!"); return done()
        elif maxprimerTm < optprimerTm:
            println("Maximum primer Tm lower than optimum Tm in input!"); return done()
        elif minprimerTm > optprimerTm:
            println("Minimum primer Tm higher than optimum Tm in input!"); return done()
        elif minprimergc > maxprimergc:
            println("Minimum primer GC% larger than maximum GC% in input!"); return done()
        elif numoutput > 1000:
            println("Too many outputs requested!"); return done()
    except JavaException as e:
        return done(False, [str(e)])

    params = dict(
        seq=seq, snploc=snploc, allele1=allele1, allele2=allele2,
        optprimersize=optprimersize, maxprimersize=maxprimersize, minprimersize=minprimersize,
        optproductsize=optproductsize, maxproductsize=maxproductsize, minproductsize=minproductsize,
        maxsizedif=maxsizedif, minsizedif=minsizedif,
        optprimerTm=optprimerTm, maxprimerTm=maxprimerTm, minprimerTm=minprimerTm,
        maxprimergc=maxprimergc, minprimergc=minprimergc,
        maxprimercom=maxprimercom, maxprimer3com=maxprimer3com,
        saltconc=saltconc, primerconc=primerconc, numoutput=numoutput,
    )
    engine = _Primer1Run(params, out)
    completed = engine.run(timeout)
    return done(completed and not engine.errors, engine.errors)


def run_primer1(sequence, snp_position, allele1, allele2, timeout=120.0, **kwargs):
    """
    Convenience wrapper. Unspecified parameters take the defaults of the
    Primer1 web form (see DEFAULTS). Example:
        run_primer1(seq, 501, "A", "G", min_product_size=100,
                    max_size_dif=2, min_size_dif=1.5, min_gc=20)
    """
    p = dict(DEFAULTS)
    for k, v in kwargs.items():
        if k not in p:
            raise TypeError("unknown parameter: %s" % k)
        p[k] = v
    seq = "".join(str(sequence).split())
    values = [seq, snp_position, allele1, allele2,
              p["opt_primer_size"], p["max_primer_size"], p["min_primer_size"],
              p["opt_product_size"], p["max_product_size"], p["min_product_size"],
              p["max_size_dif"], p["min_size_dif"],
              p["opt_tm"], p["max_tm"], p["min_tm"],
              p["max_gc"], p["min_gc"],
              p["max_compl"], p["max_3compl"],
              p["salt_mM"], p["primer_nM"], p["num_outputs"]]
    return run_primer1_string(" ".join(str(v) for v in values), timeout=timeout)


if __name__ == "__main__":
    if len(sys.argv) in (2, 23):
        arg = sys.argv[1] if len(sys.argv) == 2 else " ".join(sys.argv[1:])
        text, ok, errors = run_primer1_string(arg, timeout=120.0, return_status=True)
        sys.stdout.write(text)
        sys.stdout.flush()
        if not ok:
            sys.stderr.write(
                "\n[primer1_engine] The run did not finish normally"
                + (": " + "; ".join(errors) if errors else " (the original Primer1 hangs on this input too)")
                + "\n")
            sys.exit(1)
    else:
        print(__doc__)
