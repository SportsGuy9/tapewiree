"""Attack 01: key streams from texts Cicada referenced that no published screen has used yet.

pnotisdev STATUS 'Left to do' item 13: Liber AL vel Legis, the Old English Rune Poem and RAND's Million
Random Digits were never downloaded. Blake's Marriage of Heaven and Hell and the Tao Te Ching are added
for the same reason. Writes a KSB1 keystream file for pnotisdev's kscreen engine.

    python make_streams.py <texts_dir> <out.ksb>

Inputs (data only): liberal.md, runepoem_translit.txt, blake_mhh.txt, tao.txt, rand/digits.txt.
"""
import re
import struct
import sys
import unicodedata
from pathlib import Path

N = 29
GP = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109]
LATIN = ["F", "U", "TH", "O", "R", "C", "G", "W", "H", "N", "I", "J", "EO", "P", "X", "S", "T", "B", "E", "M", "L",
         "NG", "OE", "D", "A", "AE", "Y", "IA", "EA"]
ALIAS = {"V": 1, "K": 5, "Z": 15, "Q": 5}
ORDER = sorted(range(N), key=lambda i: -len(LATIN[i]))


def words_to_runes(text):
    """Latin text -> list of words, each a list of Gematria Primus indices (greedy digraphs, ING -> NG, IO -> IA)."""
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = text.replace("Þ", "TH").replace("þ", "th").replace("Ð", "TH").replace("ð", "th")
    text = text.replace("Æ", "AE").replace("æ", "ae")
    text = re.sub(r"[^A-Za-z ]", " ", text).upper().replace("QU", "CW").replace("IO", "IA")
    out = []
    for w in text.split():
        r = []
        while w:
            for i in ORDER:
                if w.startswith(LATIN[i]):
                    r.append(i)
                    w = w[len(LATIN[i]):]
                    break
            else:
                r.append(ALIAS.get(w[0], 0))
                w = w[1:]
        out.append(r)
    return out


def prefix(xs):
    s, out = 0, []
    for x in xs:
        s = (s + x) % N
        out.append(s)
    return out


def text_streams(tag, words):
    flat = [x for w in words for x in w]
    primes = [GP[x] for x in flat]
    yield f"{tag} runes", flat
    yield f"{tag} runes reversed", flat[::-1]
    yield f"{tag} runes atbash", [28 - x for x in flat]
    yield f"{tag} primes mod 29", [p % N for p in primes]
    yield f"{tag} totient primes mod 29", [(p - 1) % N for p in primes]
    yield f"{tag} prefix sum runes", prefix(flat)
    yield f"{tag} prefix sum primes", prefix(primes)
    yield f"{tag} word sum primes", [sum(GP[x] for x in w) % N for w in words]
    yield f"{tag} word sum runes", [sum(w) % N for w in words]
    yield f"{tag} word lengths", [len(w) % N for w in words]
    yield f"{tag} prefix word sum primes", prefix([sum(GP[x] for x in w) for w in words])


def rand_streams(path):
    digits = []
    for line in Path(path).read_text().splitlines():
        parts = line.split()
        if len(parts) > 1:
            digits += [int(c) for c in "".join(parts[1:])]
    pairs = [10 * a + b for a, b in zip(digits[0::2], digits[1::2])]
    trip = [100 * a + 10 * b + c for a, b, c in zip(digits[0::3], digits[1::3], digits[2::3])]
    yield "RAND digits", digits
    yield "RAND digit prefix sum", prefix(digits)
    yield "RAND pairs mod 29", [p % N for p in pairs]
    yield "RAND pairs reject 87", [p // 3 for p in pairs if p < 87]
    yield "RAND triples mod 29", [t % N for t in trip]
    yield "RAND triples reject 986", [t // 34 for t in trip if t < 986]


def main(texts, out):
    t = Path(texts)
    al = (t / "liberal.md").read_text(encoding="utf-8")
    al = al[al.index("Had! The manifestation"):al.index("The Book of the Law is Written") + 30]
    al = re.sub(r"\\\.", ".", re.sub(r"\b\d+\\?\.\s", " ", al))  # drop verse numbers
    rp = (t / "runepoem_translit.txt").read_text(encoding="utf-8")
    blake = (t / "blake_mhh.txt").read_text(encoding="utf-8")
    blake = blake[blake.find("*** START"):blake.find("*** END")].split("\n", 1)[1]
    tao = (t / "tao.txt").read_text(encoding="utf-8")
    tao = tao[tao.find("*** START"):tao.find("*** END")].split("\n", 1)[1]
    streams = []
    for tag, txt in [("LiberAL", al), ("RunePoem", rp), ("BlakeMHH", blake), ("TaoLegge", tao)]:
        streams += list(text_streams(tag, words_to_runes(txt)))
    streams += list(rand_streams(t / "rand" / "digits.txt"))
    with open(out, "wb") as f:
        f.write(b"KSB1" + struct.pack("<I", len(streams)))
        for name, v in streams:
            b = name.encode()
            f.write(struct.pack("<H", len(b)) + b + struct.pack("<I", len(v)) + bytes(v))
    for name, v in streams:
        print(f"{len(v):8d}  {name}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
