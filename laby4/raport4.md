Zadanie 1 - Dostęp do katalogów

Kody HTTP przed i po zmianie:

/materialy/
- Przed zmianą: 200 OK (widoczna lista plików)
- Po zmianie: 403 Forbidden (brak listy plików)

/materialy/notatka.txt
- Przed zmianą: 200 OK (treść pliku widoczna)
- Po zmianie: 200 OK (treść pliku dostępna)

/wewnetrzne/
- Przed zmianą: 200 OK (widoczna lista plików)
- Po zmianie: 403 Forbidden (brak listy plików)

/wewnetrzne/plan.txt
- Przed zmianą: 200 OK (treść pliku widoczna)
- Po zmianie: 403 Forbidden (brak dostępu do pliku)

Wpis z logu serwera:
[Wed Nov 04 12:15:54.770681 2026] [authz_core:error] [pid 11:tid 22] [client 172.18.0.1:64292] AH01630: client denied by server configuration: /usr/local/apache2/htdocs/wewnetrzne/

Wyjaśnienie:
Wyłączenie listowania (Options -Indexes) uniemożliwia jedynie generowanie spisu plików w katalogu przy braku pliku indeksowego, ale pozwala na odczyt pliku osobom znającym jego URL, podczas gdy całkowity zakaz dostępu (Require all denied) odrzuca wszystkie żądania HTTP kierowane do zasobu, blokując również dostęp do znanych plików.

Zadanie 2 - Katalog dostępny na hasło

Kody HTTP z czterech prób:
- Bez danych logowania (/panel/raport.txt): 401 Unauthorized
- Z błędnym hasłem (/panel/raport.txt): 401 Unauthorized
- Z poprawnym hasłem (/panel/raport.txt): 200 OK
- Strona publiczna (/): 200 OK

Wartość nagłówka WWW-Authenticate przy braku logowania:
WWW-Authenticate: Basic realm="Laboratorium 5"

Wyjaśnienie:
Uwierzytelnianie HTTP Basic wysyła dane logowania (login i hasło) jedynie w postaci zakodowanej prostym algorytmem Base64, który nie stanowi szyfrowania i może być bez problemu odczytany przez dowolną osobę przechwytującą ruch sieciowy; dopiero użycie szyfrowanego protokołu HTTPS zapewnia pełną ochronę transmisji.

Zadanie 3 - Uprawnienia programu CGI

Tożsamość procesu CGI (UID i GID):
- UID: 2
- GID: 2

Właściciele i uprawnienia plików w kontenerze (/lab-data/):
- /lab-data/ogolny.txt: uprawnienia -rw-r-----, właściciel UID 0, grupa GID 2
- /lab-data/poufny.txt: uprawnienia -rw-------, właściciel UID 0, grupa GID 2

Wyniki odczytu plików przez skrypt CGI:
- /lab-data/ogolny.txt: Odczyt udany ("LAB05: dokument dostepny dla grupy procesu WWW.")
- /lab-data/poufny.txt: Odmowa odczytu na poziomie systemu plików ([Errno 13] Permission denied)

Kody HTTP:
- Przed włączeniem Basic Auth: 200 OK
- Po włączeniu Basic Auth (bez logowania): 401 Unauthorized
- Po włączeniu Basic Auth (z poprawnym hasłem): 200 OK

Porównanie UID/GID i wyników przed i po zalogowaniu Basic Auth:
Tożsamość procesu (UID: 2, GID: 2) oraz wyniki odczytu obu plików były identyczne przed włączeniem Basic Auth jak i po poprawnym zalogowaniu.

Wyjaśnienie:
Uwierzytelnienie HTTP Basic jest jedynie mechanizmem weryfikacji tożsamości użytkownika aplikacji WWW na poziomie serwera Apache i nie zmienia tożsamości (efektywnego UID/GID) procesu systemowego serwera, który wykonuje skrypty CGI z uprawnieniami konta systemowego 'daemon' (UID 2).