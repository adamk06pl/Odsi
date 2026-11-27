from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.exceptions import InvalidSignature

DOKUMENTY = ["faktura", "protokol", "regulamin", "umowa"]


def czytaj(sciezka):
    # odczyt binarny
    with open(sciezka, "rb") as f:
        return f.read()


def pss():
    # sha256 mgf1 sha256 sol 32 b
    return padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=32)


def weryfikuj(klucz_pub, dane, podpis):
    # prawda lub falsz bez przerywania
    try:
        klucz_pub.verify(podpis, dane, pss(), hashes.SHA256())
        return True
    except InvalidSignature:
        return False


def main():
    # cztery dokumenty
    klucz_podpisu = serialization.load_pem_public_key(czytaj("klucz_podpisu.pem"))
    print("dokumenty")
    for nazwa in DOKUMENTY:
        dane = czytaj("dokumenty/" + nazwa + ".txt")
        podpis = czytaj("dokumenty/" + nazwa + ".txt.sig")
        ok = weryfikuj(klucz_podpisu, dane, podpis)
        print(nazwa + ".txt:", "OK" if ok else "BLAD", "dlugosc podpisu", len(podpis), "B")

    # wlasny plik
    login = "adamk06pl"
    tresc = ("Laboratorium 8: " + login).encode("utf-8")
    with open("podpis.txt", "wb") as f:
        f.write(tresc)

    # klucz 3072 prywatny tylko w pamieci
    klucz_prv = rsa.generate_private_key(public_exponent=65537, key_size=3072)
    klucz_pub = klucz_prv.public_key()
    podpis = klucz_prv.sign(tresc, pss(), hashes.SHA256())
    with open("podpis.txt.sig", "wb") as f:
        f.write(podpis)
    with open("moj_klucz_publiczny.pem", "wb") as f:
        f.write(klucz_pub.public_bytes(
            serialization.Encoding.PEM,
            serialization.PublicFormat.SubjectPublicKeyInfo))

    print("wlasny podpis")
    print("dlugosc podpisu", len(podpis), "B")
    print("przed zmiana:", "OK" if weryfikuj(klucz_pub, czytaj("podpis.txt"), podpis) else "BLAD")

    # kopia ze zmienionym bajtem
    kopia = bytearray(czytaj("podpis.txt"))
    kopia[0] ^= 0x01
    with open("podpis_kopia.txt", "wb") as f:
        f.write(bytes(kopia))
    print("po zmianie:", "OK" if weryfikuj(klucz_pub, czytaj("podpis_kopia.txt"), podpis) else "BLAD")


if __name__ == "__main__":
    main()