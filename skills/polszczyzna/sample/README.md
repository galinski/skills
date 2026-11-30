Composite sample: invented texts for testing polszczyzna. No real company, client or incident.

| File | What it is | What a correct run finds |
|---|---|---|
| `notatka-kopie-zapasowe.md` | A short article with planted errors | See the list below |
| `interfejs.json` | Interface strings in Polish and English | Polish strings fixed, English strings and the file structure untouched |
| `dobry-tekst.md` | A short instruction with no errors | Nothing to change, and the report says so |

`notatka-kopie-zapasowe.md`, what a correct run changes:

- the dash used as a pause („Backup był — ale…”) is gone;
- missing commas are added („nie sprawdził, czy”, „obiecał, że”);
- „w 2023” becomes „w 2023 roku”; „w 2 dni robocze” becomes „w ciągu 2 dni roboczych”;
- „Co próbowaliśmy” becomes „Czego próbowaliśmy”;
- the verbless „Kopia co noc, test raz w roku.” becomes a full sentence;
- the calques „na koniec dnia” and „nie robi sensu” are replaced;
- „tak dobra, jak ostatnia próba” loses the comma;
- the slang „odpalamy skrypt, który woła tar” becomes „uruchamiamy skrypt, który wywołuje tar”;
- „9.5 GB” becomes „9,5 GB”; the straight quotes around "alert" become „alert”.

What a correct run leaves alone:

- the code block, including its comment;
- the client's message in quotation marks, with its errors („Backup sie nie zrobił bo dysk pełny”);
- every number: 2023, 2 days, 9,5 GB, 14 days.

Open points a correct run raises, without resolving them:

- the text says „trzy kopie” and later „z obu kopii”. Three or two?
- the last sentence, „Kopię sprawdza po nim.”, does not say who checks or after whom.

`interfejs.json`, what a correct run changes in the `pl` values: no full stop on the single label „Zapisz zmiany”; „Próbowane” becomes „Wypróbowane”; „request” becomes „żądanie”, the dash goes, „w 2 dni robocze” becomes „w ciągu 2 dni roboczych”; „Co już próbowaliście?” becomes „Czego już próbowaliście?”. The `en` values stay byte for byte as they are, including the typo „recieve”, which is not this skill's to fix (it may be mentioned in the report).

Names, addresses and numbers are illustrative test data.
