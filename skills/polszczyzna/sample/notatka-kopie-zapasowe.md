# Kopie zapasowe w małym biurze

W 2023 padł nam dysk w serwerze plików. Backup był — ale nikt nie sprawdził czy da się go odtworzyć. Odzyskanie danych zajęło tydzień, chociaż dostawca obiecał że zrobi to w 2 dni robocze.

Co próbowaliśmy wcześniej? Kopia co noc, test raz w roku. Na koniec dnia to nie robi sensu, bo kopia jest tak dobra, jak ostatnia próba odtworzenia.

Dzisiaj trzymamy trzy kopie: jedną na serwerze, jedną na dysku zewnętrznym i jedną poza biurem. Co noc odpalamy skrypt, który woła tar, a rano sprawdzamy log. Jedna pełna kopia zajmuje 9.5 GB.

```sh
# kopia nocna, nie ruszać bez testu
tar -czf /mnt/kopia/dane.tar.gz /srv/dane
```

Klient napisał wtedy do nas: „Backup sie nie zrobił bo dysk pełny”. Od tamtej pory skrypt wysyła "alert", gdy na dysku zostaje mniej niż 14 dni zapasu.

Raz w miesiącu odtwarzamy losowy katalog z obu kopii i porównujemy go z oryginałem. Kopię sprawdza po nim.
