import os
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag

HASLO = b"Lab8-cwiczenie"
LOGIN = "adamk06pl"


def czytaj(sciezka):
    # odczyt binarny
    with open(sciezka, "rb") as f:
        return f.read()


def oaep():
    # sha256 mgf1 sha256 bez etykiety
    return padding.OAEP(mgf=padding.MGF1(hashes.SHA256()),
                        algorithm=hashes.SHA256(), label=None)


def odszyfruj(dane, klucz_prv):
    # kontrola formatu
    if len(dane) < 2:
        return None, "za krotki naglowek"
    L = int.from_bytes(dane[:2], "big")
    if L != klucz_prv.key_size // 8:
        return None, "zle L"
    if len(dane) < L + 30:
        return None, "plik uciety"
    try:
        klucz_aes = klucz_prv.decrypt(dane[2:2 + L], oaep())
        nonce = dane[2 + L:2 + L + 12]
        kryptogram = dane[2 + L + 12:]
        # tekst dopiero po weryfikacji tagu
        return AESGCM(klucz_aes).decrypt(nonce, kryptogram, None), "ok"
    except (ValueError, InvalidTag):
        return None, "odrzucono bledny tag lub klucz"


def szyfruj(tekst, klucz_pub):
    # losowy klucz aes i nonce
    klucz_aes = AESGCM.generate_key(bit_length=256)
    nonce = os.urandom(12)
    kryptogram = AESGCM(klucz_aes).encrypt(nonce, tekst, None)
    zaszyfrowany_klucz = klucz_pub.encrypt(klucz_aes, oaep())
    L = len(zaszyfrowany_klucz)
    return L.to_bytes(2, "big") + zaszyfrowany_klucz + nonce + kryptogram


def main():
    # klucz prywatny
    klucz_prv = serialization.load_pem_private_key(czytaj("klucz_prywatny.pem"), password=HASLO)

    # odszyfrowanie paczki
    paczka = czytaj("paczka.bin")
    print("rozmiar paczki", len(paczka), "B")
    print("L paczki", int.from_bytes(paczka[:2], "big"))
    tekst, komunikat = odszyfruj(paczka, klucz_prv)
    print("odszyfrowanie:", komunikat)
    if tekst is None:
        return
    tekst = tekst.decode("utf-8")
    print("tekst:")
    print(tekst)

    # odpowiedz
    slowo = input("slowo kontrolne: ").strip()
    klucz_prow = serialization.load_pem_public_key(czytaj("klucz_prowadzacego.pem"))
    odpowiedz = szyfruj((slowo + "\n" + LOGIN).encode("utf-8"), klucz_prow)
    with open("odpowiedz.bin", "wb") as f:
        f.write(odpowiedz)
    print("L odpowiedzi", int.from_bytes(odpowiedz[:2], "big"))
    print("rozmiar odpowiedzi", len(odpowiedz), "B")

    # kopia ze zmienionym bajtem kryptogramu
    L = int.from_bytes(paczka[:2], "big")
    kopia = bytearray(paczka)
    kopia[2 + L + 12] ^= 0x01
    with open("paczka_kopia.bin", "wb") as f:
        f.write(bytes(kopia))
    wynik, komunikat = odszyfruj(czytaj("paczka_kopia.bin"), klucz_prv)
    print("po zmianie bajtu:", komunikat)
    print("zwrocono tekst:", wynik is not None)


if __name__ == "__main__":
    main()