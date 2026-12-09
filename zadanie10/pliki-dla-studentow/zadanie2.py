import hashlib
from multiprocessing import Pool
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.padding import PKCS7
from wspolne import KEY, IV, CHUNK, CBC


def cbc_porcja(arg):
    porcja, iv = arg
    dec = Cipher(algorithms.AES(KEY), modes.CBC(iv)).decryptor()
    return dec.update(porcja) + dec.finalize()


def usun_padding(dane):
    u = PKCS7(128).unpadder()
    return u.update(dane) + u.finalize()


if __name__ == "__main__":
    kr = open(CBC, "rb").read()
    zadania = []
    for o in range(0, len(kr), CHUNK):
        iv = IV if o == 0 else kr[o - 16:o]
        zadania.append((kr[o:o + CHUNK], iv))

    with Pool(4) as pula:
        rownolegle = usun_padding(b"".join(pula.map(cbc_porcja, zadania)))

    sekw = usun_padding(cbc_porcja((kr, IV)))

    print("Rozmiar kryptogramu:", len(kr), "| porcji:", len(zadania))
    print("Rownolegle == sekwencyjne:", rownolegle == sekw)
    print("Dlugosc tekstu [B]:", len(rownolegle))
    print("SHA-256 tekstu (16 zn.):", hashlib.sha256(rownolegle).hexdigest()[:16])
    print("Ostatni wiersz:", rownolegle.decode("utf-8").splitlines()[-1])