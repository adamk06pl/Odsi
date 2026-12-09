import os
import sys
import time
import hashlib
import statistics
import platform
from multiprocessing import Pool, cpu_count
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from wspolne import KEY, NONCE, CHUNK, DANE

MIB = 1048576
POMIAR_PORCJA = 262144
POWTORZEN = 3


def ctr_porcja(arg):
    dane, offset = arg
    licznik = NONCE + (offset // 16).to_bytes(8, "big")
    enc = Cipher(algorithms.AES(KEY), modes.CTR(licznik)).encryptor()
    return enc.update(dane) + enc.finalize()


def przetworz(pula, dane, porcja):
    zadania = [(dane[o:o + porcja], o) for o in range(0, len(dane), porcja)]
    return b"".join(pula.map(ctr_porcja, zadania))


def mbs(t):
    return 8 / t


if __name__ == "__main__":
    dane = open(DANE, "rb").read()
    with Pool(4) as pula:
        rown = przetworz(pula, dane, CHUNK)
    sekw = ctr_porcja((dane, 0))
    print("== Krok 1 (dane.bin) ==")
    print("Rownolegle == sekwencyjne:", rown == sekw)
    print("SHA-256 (16 zn.):", hashlib.sha256(rown).hexdigest()[:16])
    bloki = [rown[i:i + 16] for i in range(0, len(rown), 16)]
    print("Roznych blokow:", len(set(bloki)), "z", len(bloki))

    buf = os.urandom(8 * MIB)
    ref = ctr_porcja((buf, 0))

    ctr_porcja((b"\0" * 16, 0))
    czasy = []
    wyniki = []
    for _ in range(POWTORZEN):
        t0 = time.perf_counter()
        wynik = ctr_porcja((buf, 0))
        czasy.append(time.perf_counter() - t0)
        wyniki.append(wynik)
    zgodne = all(w == ref for w in wyniki)

    print("\n== Pomiar 8 MiB, porcja", POMIAR_PORCJA // 1024, "KiB ==")
    print("Sekwencyjnie: czasy", [round(c, 4) for c in czasy])
    m = statistics.median(czasy)
    print(f"Sekwencyjnie: mediana {m:.4f} s, {mbs(m):.1f} MiB/s, zgodne z wzorcem: {zgodne}")

    for n in (1, 4):
        proc, calosc, wyniki = [], [], []
        for _ in range(POWTORZEN):
            t0 = time.perf_counter()
            pula = Pool(n)
            pula.map(ctr_porcja, [(b"\0" * 16, 0)] * (n * 4), chunksize=1)
            t1 = time.perf_counter()
            wynik = przetworz(pula, buf, POMIAR_PORCJA)
            t2 = time.perf_counter()
            pula.close()
            pula.join()
            t3 = time.perf_counter()
            proc.append(t2 - t1)
            calosc.append(t3 - t0)
            wyniki.append(wynik)
        zgodne = all(w == ref for w in wyniki)
        mp, mc = statistics.median(proc), statistics.median(calosc)
        print(f"Pula {n}: przetwarzanie czasy {[round(c, 4) for c in proc]}")
        print(f"Pula {n}: calosc czasy {[round(c, 4) for c in calosc]}")
        print(f"Pula {n}: mediana przetwarzania {mp:.4f} s ({mbs(mp):.1f} MiB/s), "
              f"mediana calosci {mc:.4f} s ({mbs(mc):.1f} MiB/s), zgodne z sekwencyjnym: {zgodne}")

    print("\nRdzenie CPU:", cpu_count())
    print("Jezyk: Python", sys.version.split()[0], "| pula: multiprocessing.Pool (procesy)")