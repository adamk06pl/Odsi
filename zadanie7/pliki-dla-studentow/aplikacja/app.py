"""Sejf sekretow i kalkulator - celowo podatna aplikacja do laboratorium 7.

Uruchamiaj wylacznie lokalnie, w kontenerze z pakietu. Dane sa fikcyjne.
"""
import re
import sqlite3

from flask import Flask, render_template, request, abort

app = Flask(__name__)
BAZA = "file:/dane/sekrety.db?mode=ro"


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/sekret")
def sekret():
    klucz = request.args.get("klucz", "")
    zapytanie = "SELECT wlasciciel, sekret FROM sekrety WHERE klucz = ?"
    wiersze, blad = [], None
    try:
        with sqlite3.connect(BAZA, uri=True) as db:
            wiersze = db.execute(zapytanie, (klucz,)).fetchall()
    except sqlite3.Error:
        app.logger.exception("Błąd zapytania do sejfu sekretów")
        blad = "Wystąpił błąd. Spróbuj ponownie."
    return render_template("sekret.html", klucz=klucz, zapytanie=zapytanie, wiersze=wiersze, blad=blad)


WZORZEC = re.compile(r"\s*(-?\d+(?:\.\d+)?)\s*([+\-*/])\s*(-?\d+(?:\.\d+)?)\s*")
DZIALANIA = {
    "+": lambda a, b: a + b,
    "-": lambda a, b: a - b,
    "*": lambda a, b: a * b,
    "/": lambda a, b: a / b,
}

@app.route("/kalkulator")
def kalkulator():
    wyrazenie = request.args.get("wyrazenie")
    wynik = None
    if wyrazenie is not None:
        if len(wyrazenie) > 100:
            abort(400, "Wyrażenie jest zbyt długie.")
        dopasowanie = WZORZEC.fullmatch(wyrazenie)
        if not dopasowanie:
            abort(400, "Nieprawidłowe wyrażenie. Oczekiwano: liczba operator liczba.")
        a, operator, b = dopasowanie.groups()
        a, b = float(a), float(b)
        if operator == "/" and b == 0:
            abort(400, "Dzielenie przez zero.")
        wynik = DZIALANIA[operator](a, b)
    return render_template("kalkulator.html", wyrazenie=wyrazenie or "", wynik=wynik)

#@app.route("/kalkulator")
#def kalkulator():
#    wyrazenie = request.args.get("wyrazenie", "")
#    wynik = None
#    if wyrazenie:
#        try:
#            wynik = eval(wyrazenie)
#        except Exception as exc:
#            wynik = f"Błąd: {exc}"
#    return render_template("kalkulator.html", wyrazenie=wyrazenie, wynik=wynik)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
