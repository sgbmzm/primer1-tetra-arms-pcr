"""Primer1 Plus: ready sequences for primer design - chromosome Y (GRCh38/hg38) and mitochondria (rCRS).

Data (folder data/, built by tools/build_data.py):
  chrY_GRCh38.seq.gz  - chromosome Y, GRCh38 (NC_000024.10), from yDNA_tool
  y_snps_hg38.zip     - Y SNP names and hg38 positions (from Msnps_hg38.vcf.gz of y-mt-dna-analyzer / YBrowse)
  mt_tree.tsv.gz      - mitochondrial tree: branch, parent branch, mutations (YFull MTree, from y-mt-dna-analyzer)
The rCRS sequence (NC_012920, 16569 bases) is embedded below (from y-mt-dna-analyzer).
"""
import base64
import gzip
import os
import re
import sys
import zipfile

FLANK = 500          # bases on each side: the window is 1,000 bases with the SNP at position 501
MT_LENGTH = 16569
POS_BUCKET = 100_000


def data_path(name):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, "data", name)


# ---------------- chromosome Y ----------------
_chry = None


def chry():
    """The Y sequence (bytes, upper case). Loaded on first use (about 57 million bases)."""
    global _chry
    if _chry is None:
        with gzip.open(data_path("chrY_GRCh38.seq.gz"), "rb") as f:
            _chry = f.read()
    return _chry


def _y_zip():
    return zipfile.ZipFile(data_path("y_snps_hg38.zip"))


def _name_key(name):
    k = re.sub(r"[^A-Z0-9]", "", name.upper())[:3]
    return (k + "__")[:3]


def y_by_position(pos):
    """SNPs known at an hg38 position: list of (pos, ref, alt, names)."""
    out = []
    try:
        with _y_zip() as z:
            text = z.read(f"by_pos/{pos // POS_BUCKET:04d}.tsv").decode()
    except KeyError:
        return out
    key = f"{pos}\t"
    for line in text.splitlines():
        if line.startswith(key):
            p, ref, alt, names = line.split("\t")
            out.append((int(p), ref, alt, names.replace(";", ", ")))
    return out


def y_by_name(name):
    """SNPs with this name (case does not matter): list of (pos, ref, alt, names)."""
    name = name.strip()
    try:
        with _y_zip() as z:
            text = z.read(f"by_name/{_name_key(name)}.tsv").decode()
    except KeyError:
        return []
    want = name.upper()
    positions = sorted({int(line.split("\t")[1]) for line in text.splitlines()
                        if line.split("\t")[0].upper() == want})
    out = []
    for p in positions:
        out.extend(r for r in y_by_position(p) if want in [n.strip().upper() for n in r[3].split(",")])
    return out


def y_other_allele(pos, ref, alt):
    """Allele 2: the allele that is not in the GRCh38 sequence at this position.
    (GRCh38 Y comes from an R1b man, so for some SNPs the sequence has the derived allele.)"""
    base = chr(chry()[pos - 1])
    if alt != base:
        return alt
    return ref


def y_window(pos):
    """1,000 bases around an hg38 position, the SNP marked [X]. Returns (text, base, n_count)."""
    seq = chry()
    if not 1 <= pos <= len(seq):
        raise ValueError(f"position must be between 1 and {len(seq):,}")
    start, end = max(1, pos - FLANK), min(len(seq), pos + FLANK - 1)
    left = seq[start - 1:pos - 1].decode()
    base = chr(seq[pos - 1])
    right = seq[pos:end].decode()
    text = left + "[" + base + "]" + right
    return text, base, text.count("N")


# ---------------- mitochondria ----------------
RCRS_EMBEDDED = (
    "eNpdm0uaJEcIg8/Gx4KdV9z/LO6UfhFlezw91VVZmfEAIQQxtV1dM9url/39u/X3ovr7fWZq/l7t3xs7f393/y7+/tn+vjT6b/VZ"
    "T09t6arv5XzvrG7Q+snt/7739/r7Un+vv1v+fePvo7/r/p65jGG/v61v7d+d/q6o0gffeP9u//fv3+vv97/x/t3u+/P36v7+Pfvv"
    "nb9rdSH/f/f4e5wGoTF/g/vu8k1Qv35XN5d+//HR91v7v9XP7/bf7No30UhKt/hW65sL39Bdvp9TXoDS7cYvvyeu5qZFLa3Hd9tb"
    "Vb39PcP7oztyF5ZpM6ryTy3Jd8l6Pb+ZN8MfXaAlbY87f7RZHpPv8V2tEdbvXKZuGN+YVhv62cj3jdUO1ndfPbO/tdZq/308MieZ"
    "FbamddbafPtk2/qG9q3Nrs1A1refuWilPO3v/qN5tCzjG8mUbERL8d1Wr+szSW3ByGL8Lf0jI2wZih6ibdI8hjFkpnaD8j6PrPVb"
    "Ds1JE/2+KBvUB99Iv7HXLebnIpqbzWlkHXpAa6P1pNz2G533bMqu0yMLl417IWMK603Rx5q0vba9GPqa39NWaevKqy0T8aC/PbGJ"
    "2SULi5Ava9m98/L28vM9L3kzK6bHe/v1MO+AnyfDak1aN9ej4zl749YmdWP9cjANyTs6ZSj5FqE1txXeFJaqpzW7LqPRrmoztRsa"
    "wOqug0F/e/mt8jdPPV97J+uyg2TpPysr7+A3NM/4++5o/eTctcON1tbrvffsCmz8zEbPNGB8ltHjmwoIbGKFGX0vte92Ae/N9xQN"
    "XUOdPff9fAEH0HKOjfBWts4+vWYrH5ALV9a3bH5jexgtyDdfAbleC5K+2w3wNQcA2JeR3jM0MOrOhjlfJ2Ns+fZgujhdsMZW2wB8"
    "G5n9e7BVQ/cXHAIEI17oAuhjTziULrEtaPG1uQYpgamxbogY9u+Z82Tb0Tp2KMg42DRP1MyWLw0DfU4kQGUunnb7MztC2cvBHcfk"
    "8Rg0evmfF9KAqT1rLYyjZOMhAqlS9P1gQHPyqgCm7MQ67AxoXr/oKVMdrpAP65sEgcmgNeGxV88AOIRe/9kLpA597T0YR0Ct9hBi"
    "16vxGfYapo0hgA1f8OgKxCpHGYwe0/OYWvN9xEaIag9gNrV2+sYIPpvyndo7rOWUXxmfK1GtBadFbAaG1ziyxEygfE1bPL4df+p5"
    "fatQBqp1jFIg9CxZuvHsBDPePwK5w+oxjAX3iHFtjoWRFN9oYqXDqPfk2wkTDviJIpSHEl+w14umLfHaWG00UxBxuFWwk2nMOnaH"
    "wvjJdkzGojdsxTPQLsOzXQTH+R4ihzG72zA8B2UM44CjoBEFchgEmv1zCFZAtvNobWWF2RdtP0js7dE4Nqtqr7YlEekhlks4BuC0"
    "uNgBq6sYapsRKJntOr6JZSdsrldSkUNj1H6NAp3R3GFPoVJEAe4uC2rRKfs5lutF0ZJvhy4Jhu2kYgnjtbHb/F39T7ipyYZCwSSe"
    "yL/Llqt7a4W8OIJJ8zOFRk9sOzHAtkmU9U/DVMGXTOc1wTaWykSdE8AZ8s/Cj8dzz3h3iUoFoS0TdphqMENgpU+38wA/dm1HC70d"
    "iF6xYxNqQYS3z0DRh/QjkdbcIEz82yFByPTNJgZWTPcitamSKUU9jsvrcWAhNC4UaB1dFxOdpC/76D1vwUzhbg0y2y5jm/2wxT9s"
    "mYsFi0h53yYUG0rnhTHVakfidnoo95ogOcmK+VgQ24ytbhbeSZKbcNeGvpKmQrG6QFg4J4Nk03Njo4utwiGf8NokhCZkhTN3lvHb"
    "Poe5Nn0bu68xQcAn82DE3/teh+mYxHpZNDnN3LdaSFTCxpJgJH50JcbYOMEXls7L600mKnJDXSCvso2Bq7aQOu/e8FPN0Fi84S67"
    "RplmOTTsjjdtov+SX5KMEJGcrC9QMGgK+F0MwM9bLBVaA8g4Z6/QJAKLeY1BxqCZnIKNqsVZ8YNx4lAkwp23On7dJGgNdSBTbXSG"
    "ch5gvpZcr03KX9pcoHUwTnMaLHfDr/wl2J4d/LzcRHJMB53HO2j4mTiS9tS59zxWBSoneI0jMIkyGw7HYKWWPLqddcZBDNNQK7Ju"
    "s+fFYxoLWhYCGHMEW4zR0cIgFJIdXh+BYnH1gm+8e16WHY5JoiCRwBZs70sAIJQ4D7Hja8BjCmSPsw4x6DxJPhKijEVepsWj9DAl"
    "+xDDDen0FbCzBVuK7VPelgSvnpriBAB2b/Cui0kwRrntOEVhQdhBW9OTlJaMqEORKgBeHtOGrnj7CIB1ATk6QWSTvgu0AIOugIoS"
    "zhw9i8faUS4HXShPTcinAUSkQ0a5BADlzsa8NksPl6iwoY6JWHu4Re7fqNgXCoA20lzksMsqvcXNCjTEC7JAyrJ2Y3SuKI4Vmglj"
    "4OtxUlJ8rWEoBlBCTrXRhjYGQ7q64f5rIbIhAmTwtkBn5IvCxmZbDwGUhHSTcdo6icmOCSQSJ32SdxlYknGTPonmB04JTKSQ74Gg"
    "fB5B3Ls9MIORlEWIMN9H4JItoP+BPfbQITm1LVQiDHmOgX7Yq0k+aVzdRigLNWxYnLfJpoZkGZFvzbA1ULmXzVszWLKLigQqJm77"
    "YXt1pQnOMjQo9yA0Lyu8hCVn61wbSXAGmaOd4hNsO7mllKi10hMVyrr8s6gQCr3T8ZTymo0zdqyhrQawf74mjqoVVypuofXkWjJj"
    "Ay85Hgi5P8yaKLXWlS1gaJtIt+D6kbWQzLZhstZn4qCW64b1GxsooBckhoz4u1AMMhllUwlqihthiMYcR6tjDZM4ZTdra8NNdIOI"
    "KGpj92jD/Wx+L27EDLQOQ3a+T6YnC3scHAlzQzNxnppodJesLDpDiCR8AFEZlTBRoBMIOuR0JjYDAhpHNpGh47A1EdyUvjb6k1IH"
    "FLykeHKNI6dDGWfJDAzW5qLO3QnoxZ5aCh/oKuRyIEWOyw3TsIBudSZMpQabnGByOwefhyAkwEJFaaueAqHKtiFQZQAa5DqEFTu4"
    "aCtJdLyl5hlDnidlLr+RDhppNuI5dvKIq2cxF90maYShyyrq5Q0d6dqDP7HDaaWFMpZxoTReQGoKjnieK/hONWxNlgob2CSZpt1t"
    "Ng1KTNKAyGgp4tn3nSh7Bguaxl8o6ZXDmDMyxYEJwxoiwZhVx+OsjJ9kCTQBusZtaUZgGStEkW/DMczJbc8sRwih7HJ+koWOmGt9"
    "pGqSQVtVcInUYperSXYRR/e4T59IjNFulOeZCK8WFWByDh6WeChMuFyLRgbgdBbcqzLJgftWtcnDz40WNW+JuE5ckfRgKqlXHlhS"
    "e9xKfct82SMxpsNnGpgs0oLpVGDqPesY02VjRXJhfAg6DsUX1XkuRgDnD3U6pGWhOpSabJ4UvQbrrWQqxsS6hST1JpFq6s0Wgn31"
    "2hOc1fgBQ5yagsYEpCc5/EaxoaAk9cDggetDJNfGsHBfe5iz4uGbL42oDkod5nSK8sx3IT+m73JJR2AYzWAj3oPJxMPoo7pTqkeZ"
    "xHUiay4sEOrdr2gHt7oaZTKd1FA3XjDI/yk6U8VzmDBuv+p30kcHoSQESZv6MqmFo8XY6t0h2BPBZQm7x2XQ4lKnJiG4QtGVECfp"
    "9J5AuA2V3AO+SdG89kS2CjUuLDZi154GstGVyVtc7brKPqpUWEjmV8nNosFBLai2T9LFOsxH07XTTCHdOxWwAz/YWE+n+t06MeHa"
    "OIz4xIU3MGdZP/U+JNntK41SC7hSO96AoFlXiAGlXkwl7aqIJomM8J50RgzCWopxKRInRqFOTASauQQyyavFLKS8uu/Sq0JuMKYg"
    "8NHo+s/wT8QFqjfqOXqK06cJfDpHbOPEZDschkwvloR2m3aJ+KKbc6KHumzZwUqiy/EDik7WJzoSKSGb0jMpVEcdh6TN21KIylEd"
    "6PREca/nAXvuntehtWvxf1z6KJghBWauCej3sWZKlNQk3CPQVF1+VG07BPR4oUDOSviV3HsjZfaJ3x2Ic/YgkmY5btKgU+H5UTyw"
    "cD8x9e3XMmQwrWRM5ZpMZAo4NiA3Edzw5ysrE2bob3HVAm3Vcr3aDcCXJFtmEqzGOAiOJexORUJwpP4d8tBJZdZrN+mXgfmXwUCc"
    "IwXQfOXkxMc8NP/g8p7lOF72FTc3mQWNMZQ0a4+UU3ZWgNvL3xdOg+QcSHWp0smO99mh+loE6FRIYdrQQdQHKqJFo6Puc819Smad"
    "NmWLuvasSmm4NqMNqrp0CC+ZFL2DZu2mkKwGEXivw0s5EU1UiV6betggq6aVId12A/8tgtWe9UOdL0uiYgP2W0bysnmZ07MDt//h"
    "fEaSoXPOcM/EQ7rdKWb2NgZTGlR20y6mOAXGDMBNYJ6Tj684vmTudZyyUnyEikRyP/iceqGPUhqEpBC5O4W1OHUU2t7ANJZf6IAb"
    "SeG3pyELNTQQ7ADGSBBUk1xogoK6Y0Ip6bxVvboThRTAflMRcJSIUpwI3CeNhdubAT5ppK4DBx190i8JP4V3SaJOzY14nzbHTbL8"
    "bAPXTGfAdYtRg0wqv7S4XTrSKCLRalPUfBkJxZAor7SFuNw3l7chflaaB6msCbLq+uaWsuJJttl5ygL4em0QoQOEWUzKbiR0oBcR"
    "a5+MYWir46jgk5cynXPTJ+BOYuC+DoKwDRLuvrwweRbVp/3N6JA9XnHjqq1X2Sj6RirJHLWCpcMpBYSFdA60mwIO7UpQ/Mfq4YsF"
    "7WNlQ7gnMN8pZs+kL1LT/uHN1whgYdntIqRdPekLglu/sjdQUpQRMJalewmNabMRPxtdk0gC+QIRJx1KIMZuSjoI4hgHLttOGyt6"
    "NN3PT4REZEXlapqJLoWf9KZ2QuWmOr4Z2/yvEl8pEVtxnacNXxEroTsOAFt5u+ngCVKGPEwyAUJcX4foBmmQ/P2gcWWSXvNBM6Vb"
    "1354WrJ7viuUA6hD/6bKeC0RgfNAkft89qrRlRz7lOyA8qYRF2LFuwbyiKyX12/K3kF0C2QUMZWEB7LSR3dBrPtatsaY75TRQ0Lz"
    "owhHCdvNfUVPXJyRjLqjc5nlZGrkTaFd5HhXuLE4CAdK3wqN6O4qqks4KX1D0OdKZ7yTxrHGMED97qudby6DV13LVqC2LnN32+Op"
    "lzFT1Cz0eprL+mTLiJuTkAxiXbpnIc+9b5v+47r+EyqygaE5HyB2Pi4VFdVaGWqw5+We2VNvaSiQ/uHmU+qsr6k6FGko21wbYVLC"
    "jqrxQtDSTjYXBCnuV2iHUFDdl5Z6ZxLM4XyDgDB4M1069MHtXH/igRMSOg5XaC9Nw23axgwkkxLOtdOQ6V7bCGWMqIppjaa+3r/J"
    "bV+z+U9vUso8nSp74DUp2TUDhQv0Ff5M1/qKuPMS2kSkpFD22NnUq8KhO0nL5inpFLrJ1E2iInm/fvmhhlGpz5J8ejBzVeTqq0Hv"
    "dWz07Gs/AKutjm5g8ui4BcqUfzvMI8QXcQCd3vEklSeH4tprJHCtRMB2Ou41ZV+Dh6M8PCeFjblWg+hOfXS7/iO4uTY5r2soK4+W"
    "3TmxtFfOdzMT0Au9musP7tdSNf0qPRwvgZdTYdrjBe5gRNakf6te48gJIhn+HBYlw0uQwSTqpwqR7iTkR7dsN+ekOLHwI0a8sJ7M"
    "M5ke4Wj3QKxqf1TYdyQkjMP9x6xkQv31MFNV7bpua/hdei0Dy3f4g9y1kmoSn9uFtH3tX++U0Q3SmzAxuBwKSb9uvxbN/in3wjEL"
    "PXnfPCnspocliRClmWuQDubXD61LF+mGByVbJktLA80NKcrZA9+gZxqINi1Qp4EyxonIOK8lJ0JBxOZNq0l6ZiJKTrLPZFteEFQ5"
    "Cv8kXD5dE+hNE/BjR9GLiVZM+xI39ME4Rh3HA9uuMEQ3YUgQ40FWtBG/tiZ6Ol3qJL1OU0Vdu2eqDswlJKGuEwXisanLebrvmB9J"
    "VN/RtqqfVrNQ7Mg9Q0jYFBUzzR9H7dcEk1NOOdjnzYrQRbPUzHX7pmGS1scrB1IUzsGYn2bVaLRNCnOFt9ep8Y469iU3RVvqi23x"
    "yZxomDt81MeKnXzSobWxsHeELr2T+/TdvgSR2h+7j2JKmwUZCmR+KPKj04ig1MXRQmwcKni5J40Lm2zrWTRdl+n8MRQMNZRN7lI5"
    "BAThtlDIHH1IlLqEexvTcJX27om/OQ287ASFeHICNAW+a5/YlDups6x7qQAy2tTD+6nzFx1eQ9PSdf26ib9pWYqyXmZyDNiiUXCc"
    "sk6/9twUHLUSM6Ralw7DbyrF2G2O16WO/BvcoqhQg3b5h7Me2aM0A20IzHGgfZbTKYaZDs6pTtf/nRyoUszpMyofCohfnRIyfSO0"
    "3adV506JpLFitrOCdbuWRPpVblI9SqfB1m/AfcfFNha/qEzRsff0KFSLOyt77ddz/Vn1osMQQU+h5GCT2wBSN+g753cMYO9nvbJb"
    "srLUDdJ2m+7LnWgfk0SlEr3mslh3IuW8FO0OnRMhTmmH40t05nOCeveOBuZQXGpdG3gPGaYkPbTuuCvER5RyRjarmg43khJOzfmg"
    "7avV3SEzt9Ja4uGGqSf7zE4nNKXs2wTCI+G/BykQXyqHRqEAT+hNE3m6I19WPUlQ7oCbQ2W4Aoe0O/yaId3I5o5A5hOUjZxRQgNE"
    "0W0aYk4z9ZlA0/k3ecyckjuVy/A2DqNGm+kkBMRSzobOUGMopNV1CXnINGavUc41mExnf7Ini0J9B85yNF/S6L+Edfsw"
)


_rcrs = None


def rcrs():
    """rCRS, 16569 bases (position 3107 is N)."""
    global _rcrs
    if _rcrs is None:
        import zlib
        _rcrs = zlib.decompress(base64.b64decode("".join(RCRS_EMBEDDED))).decode().upper()
        if len(_rcrs) != MT_LENGTH:
            raise ValueError("bad rCRS length")
    return _rcrs


def mt_window(pos):
    """1,000 bases around an rCRS position, the SNP marked [X]. The mitochondria is circular: wraps 16569 -> 1."""
    seq = rcrs()
    if not 1 <= pos <= MT_LENGTH:
        raise ValueError(f"position must be between 1 and {MT_LENGTH}")
    i = pos - 1
    left = "".join(seq[(i - k) % MT_LENGTH] for k in range(FLANK, 0, -1))
    right = "".join(seq[(i + k) % MT_LENGTH] for k in range(1, FLANK))
    base = seq[i]
    return left + "[" + base + "]" + right, base, (left + base + right).count("N")


_MUT = re.compile(r"^!*([ACGT])(\d+)([ACGT])!*$")
_tree = None


def mt_tree():
    """{branch name upper: (branch name, parent, [mutation tokens])}"""
    global _tree
    if _tree is None:
        _tree = {}
        with gzip.open(data_path("mt_tree.tsv.gz"), "rt", encoding="utf-8") as f:
            for line in f:
                parts = line.rstrip("\n").split("\t")
                if len(parts) == 3 and parts[0]:
                    muts = [m.strip() for m in parts[2].split(",") if m.strip()]
                    _tree[parts[0].upper()] = (parts[0], parts[1], muts)
    return _tree


def parse_mutation(token):
    """'T16519C' / '16519C' / '!G15649A' -> (pos, from, to) or None. A bare position '16519' -> (pos, None, None)."""
    t = token.strip().upper()
    m = _MUT.match(t)
    if m:
        return int(m.group(2)), m.group(1), m.group(3)
    m = re.match(r"^(\d+)([ACGT])$", t)
    if m:
        return int(m.group(1)), None, m.group(2)
    if t.isdigit():
        return int(t), None, None
    return None


def mt_other_allele(pos, frm, to):
    """The allele that is not in rCRS at this position (for Allele 2)."""
    base = rcrs()[pos - 1]
    if to and to != base:
        return to
    if frm and frm != base:
        return frm
    return ""


def mt_branches_with(pos, alt=None, limit=12):
    """Branches whose mutations include this position (and this new base, if given)."""
    out = []
    for name, parent, muts in mt_tree().values():
        for m in muts:
            p = parse_mutation(m)
            if p and p[0] == pos and (alt is None or p[2] == alt):
                out.append(name)
                break
        if len(out) >= limit:
            break
    return out
