import hashlib
from multiprocessing import Pool
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from wspolne import KEY, CHUNK, DANE


def ecb_porcja(dane):
    enc = Cipher(algorithms.AES(KEY), modes.ECB()).encryptor()
    return enc.update(dane) + enc.finalize()


if __name__ == "__main__":
    dane = open(DANE, "rb").read()
    porcje = [dane[i:i + CHUNK] for i in range(0, len(dane), CHUNK)]
    with Pool(4) as pula:
        rownolegle = b"".join(pula.map(ecb_porcja, porcje))
    sekwencyjnie = ecb_porcja(dane)

    print("Liczba porcji:", len(porcje))
    print("Rownolegle == sekwencyjne:", rownolegle == sekwencyjnie)
    print("SHA-256 kryptogramu (16 zn.):", hashlib.sha256(rownolegle).hexdigest()[:16])
    bloki = [rownolegle[i:i + 16] for i in range(0, len(rownolegle), 16)]
    print("Wszystkich blokow:", len(bloki))
    print("Roznych blokow:", len(set(bloki)))