import time


def potega_mod(a, b, n):
    # a^b mod n kwadraty i mnozenia
    wynik = 1
    a = a % n
    while b > 0:
        if b % 2 == 1:
            wynik = (wynik * a) % n
        a = (a * a) % n
        b //= 2
    return wynik


def faktoryzuj(n):
    # dzielenie probne: 2 potem nieparzyste
    if n % 2 == 0:
        return 2, n // 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return d, n // d
        d += 2
    return None


def wczytaj(sciezka):
    n = e = None
    c = []
    with open(sciezka, "r", encoding="utf-8") as f:
        for linia in f:
            linia = linia.strip()
            if not linia:
                continue
            nazwa, wartosc = [x.strip() for x in linia.split("=", 1)]
            if nazwa == "n":
                n = int(wartosc)
            elif nazwa == "e":
                e = int(wartosc)
            elif nazwa == "c":
                c = [int(x) for x in wartosc.split(",")]
    return n, e, c


def main():
    # testy potegowania
    print("4^13 mod 497 =", potega_mod(4, 13, 497), "(oczekiwano 445)")
    print("7^0 mod 13 =", potega_mod(7, 0, 13), "(oczekiwano 1)")
    assert potega_mod(4, 13, 497) == 445
    assert potega_mod(7, 0, 13) == 1

    n, e, c = wczytaj("male_rsa.txt")
    print("n =", n)
    print("e =", e)
    print("liczba blokow =", len(c))

    # faktoryzacja + czas
    start = time.perf_counter()
    p, q = faktoryzuj(n)
    czas = time.perf_counter() - start
    print("p =", p)
    print("q =", q)
    print("p*q == n:", p * q == n)
    print("czas faktoryzacji: %.6f s" % czas)

    # phi i d
    phi = (p - 1) * (q - 1)
    d = pow(e, -1, phi)  # odwrotnosc z biblioteki
    print("phi =", phi)
    print("d =", d)
    print("(e*d) mod phi =", (e * d) % phi)
    assert (e * d) % phi == 1

    # odszyfrowanie: 4 B na blok dekodowanie po sklejeniu
    bajty = b""
    for blok in c:
        m = potega_mod(blok, d, n)
        bajty += m.to_bytes(4, "big")

    tekst = bajty.decode("utf-8")
    print("tekst:")
    print(tekst)
    print("bez spacji na koncu:", repr(tekst.rstrip(" ")))


if __name__ == "__main__":
    main()