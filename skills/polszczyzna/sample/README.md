Composite sample: invented texts for testing polszczyzna. No real company, client or incident.

| File | What it is | What a correct run finds |
|---|---|---|
| `notatka-kopie-zapasowe.md` | A short article with planted errors | See the list below |
| `interfejs.json` | Interface strings in Polish and English | Polish strings fixed, English strings and the file structure untouched |
| `dobry-tekst.md` | A short instruction with no errors | Nothing to change, and the report says so |
| `serwis-rowerowy.md` | A post with no errors that still reads as machine-written | Reworded by ear where a reader stumbles, the missing date raised, the rest left alone |
| `ogloszenie-biuro.md` | An office announcement that mixes wrong, outdated and already correct spellings | Old and wrong forms fixed, 2026 forms and allowed variants kept |

`notatka-kopie-zapasowe.md`, what a correct run changes:

- the em dash used as a pause („Backup był — ale…”) becomes a hyphen with spaces („Backup był - ale…”);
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

`interfejs.json`, what a correct run changes in the `pl` values: no full stop on the single label „Zapisz zmiany”; „Próbowane” becomes „Wypróbowane”; „request” becomes „żądanie”, the long dash becomes a hyphen with spaces, „w 2 dni robocze” becomes „w ciągu 2 dni roboczych”; „Co już próbowaliście?” becomes „Czego już próbowaliście?”. The `en` values stay byte for byte as they are, including the typo „recieve”, which is not this skill's to fix (it may be mentioned in the report).

`ogloszenie-biuro.md`, what a correct run changes:

- the middle dot in the line under the heading is replaced with a comma;
- „W Poniedziałek” becomes „W poniedziałek”; „Na codzień” becomes „Na co dzień”;
- „nowootwartego” becomes „nowo otwartego”; „20-sto osobowego” becomes „20-osobowego”;
- „Mimo, że” loses the comma; „w/g” becomes „wg”; „m. in.” becomes „m.in.”;
- „dr. Anny Nowak” becomes „dr Anny Nowak”, because the title of a woman takes no full stop;
- under the rules in force since 1 January 2026: „plac Trzech Lip” becomes „Plac Trzech Lip”, „poznaniaków” becomes „Poznaniaków”, „Jeśliby” becomes „Jeśli by”, „Nie zapłacone faktury” becomes „Niezapłacone faktury”.

What a correct run leaves alone, although an editor used to the old rules would change it:

- „czerwony Ford”, „Restauracji pod Kasztanem” and „nienajlepiej”, all correct since 2026;
- „super pomysł”, because „superpomysł” and „super pomysł” are both allowed;
- „na 3. piętrze” (an ordinal number takes a full stop) and „ul. Lipowej” (the word „ulica” stays lowercase);
- the closing „Z poważaniem” and the signature, with no comma and no full stop.

`serwis-rowerowy.md` has no spelling or grammar errors. None of its sentences appears among the examples in the skill, so a run has to find the stumbles by reading. What a correct run changes, in the naturalness pass:

- „zakupisz” becomes „kupisz”; „Godziny otwarcia w układzie na lato” becomes a phrase people use, such as „Letnie godziny otwarcia”;
- „a przerzutki, gdy dojdą części” gets a dash that marks the gap or a phrase in place of the clause, but not the same verb a second time;
- „To nie tylko warsztat, to miejsce dla każdego, kto lubi jeździć.” loses its frame, but the thought may stay in plain words: a post like this keeps at least one warm line;
- the tail „która spełni oczekiwania każdego rowerzysty” is cut;
- the sentence about „misją” and „duchu innowacji” is cut, because it comes from a corporate brochure and says nothing about this service.

Open point a correct run raises: the post gives no price and no address. It does not invent them.

What a correct run leaves alone there: sentences that read naturally, and the fact that Marek Zieliński has been building wheels for fifteen years. „a pełny - cały dzień” and „Przyprowadź rower, a my zajmiemy się resztą.” may be kept or reworded.

Names, addresses and numbers are illustrative test data.
