# galinski/skills

[English](README.md) · **Polski**

To skille dla agentów AI, które wykorzystuję we własnej pracy. Jedna prośba do agenta
zastępuje popołudnie spędzone na osobnych poleceniach, wyszukiwaniu
i kopiowaniu. Część skilli jest przeznaczona dla osób, które w biurze dopiero
zaczynają pracę z AI, a reszta dla programistów, którzy chcą szybciej tworzyć
i utrzymywać aplikacje.

Skille są zapisane w otwartym formacie [Agent Skills](https://agentskills.io),
więc może z nich korzystać każdy agent, który czyta pliki `SKILL.md`: Claude
Code, Codex, Cursor, GitHub Copilot, Gemini CLI, OpenCode i inne. Skrypt
testowy w tym repozytorium działa na razie tylko z Claude Code. Jeśli
sprawdzisz skille w innym agencie, podziel się wynikami w zgłoszeniu (issue).

Każdy skill to zwykły folder. Zawiera plik `SKILL.md` z opisem metody, mały,
zmyślony przykład w folderze `sample/`, na którym można go wypróbować, oraz
testy w folderze `evals/`, które określają, co skill robi i czego odmawia.
Każdy skill czyta Twoje pliki i zapisuje raport w jednym folderze:
`./<nazwa-skilla>-out/`. Żaden nie potrzebuje internetu. Raport powstaje
w języku, w którym napiszesz prośbę.

## Skille

| Grupa | Skill | Co robi |
|---|---|---|
| Biuro | [`deadline-extractor`](skills/deadline-extractor/) | Wypisuje z umów i pism wszystkie daty, terminy, okresy wypowiedzenia i obowiązki cykliczne w jednej tabeli z cytatami. Jeśli nie wiadomo, od kiedy liczyć termin, pisze to wprost, zamiast zgadywać. |
| Biuro | [`evidence-finder`](skills/evidence-finder/) | Znajduje w folderze dokumentów fragmenty, które potwierdzają jedno stwierdzenie albo mu przeczą, i podaje je z dokładnymi cytatami oraz osią czasu. |
| Biuro | [`process-from-email`](skills/process-from-email/) | Na podstawie wyeksportowanego wątku e-mailowego pokazuje, jak naprawdę przebiegał proces: kroki, osoby, czas oczekiwania i decyzje. |
| Biuro | [`report-teardown`](skills/report-teardown/) | Ustala, skąd pochodzi każda kolumna raportu przygotowywanego regularnie, i wskazuje, co jest wpisywane ręcznie. |
| Biuro | [`polszczyzna`](skills/polszczyzna/) | Sprawdza polski tekst: gramatykę, pisownię (zasady z 2026 roku), interpunkcję, typografię, kalki z angielskiego, żargon programistów i sformułowania poprawne, ale takie, jakich człowiek by nie napisał. Najpierw ustala, które zasady pasują do danego tekstu, a potem poprawia. Nigdy nie zmienia faktów, kodu ani cytatów. |
| Biuro | [`deutsch`](skills/deutsch/) | Sprawdza niemiecki tekst, także tłumaczenie maszynowe i pliki tłumaczeń (JSON, YAML, PO): gramatykę, pisownię (zasady z 2024 roku), interpunkcję, wyrazy złożone, formę Du lub Sie, kalki z angielskiego i polskiego oraz konwencje interfejsu. Obsługuje niemiecki z Niemiec, Austrii i Szwajcarii. Każdą zmianę wyjaśnia w języku prośby, więc nie trzeba znać niemieckiego. Nigdy nie zmienia faktów, kodu, zmiennych ani cytatów. |
| Kod | [`shell-call-audit`](skills/shell-call-audit/) | Znajduje każde miejsce, w którym kod w PHP, Ruby, Node, Perlu lub Pythonie wywołuje polecenia systemowe, i ocenia je jako bezpieczne, do sprawdzenia albo niebezpieczne. |
| Kod | [`schema-smell-audit`](skills/schema-smell-audit/) | Czyta zrzut struktury bazy danych i wypisuje kolumny, wartości domyślne i indeksy, których nikt nie potrafi wyjaśnić. |
| Kod | [`integration-map`](skills/integration-map/) | Pokazuje każdy zewnętrzny system, z którym łączy się aplikacja, sposób połączenia oraz to, która kopia danych jest nadrzędna. |
| Kod | [`upgrade-pipeline`](skills/upgrade-pipeline/) | Przygotowuje plan aktualizacji i konfigurację CI (automatycznego budowania i testowania), w której agent jako pierwszy poprawia kod po każdej zmianie wersji zależności, a osobna kontrola nie pozwala mu zmieniać testów. |
| Bezpieczeństwo | [`runtime-cve-check`](skills/runtime-cve-check/) | Sprawdza, które wersje PHP i Node naprawdę działają w projekcie i czy dotyczy ich wskazany komunikat o podatności. |
| Bezpieczeństwo | [`browser-agent-sandbox`](skills/browser-agent-sandbox/) | Sprawdza przeglądarkę, którą steruje Twój agent (profil, sesje, pliki, domeny), i testuje ją na stronach z ukrytymi poleceniami. |

## Przeczytaj, zanim uruchomisz

Publiczne skille to instrukcje, które Twój agent wykona z Twoimi
uprawnieniami. Niektóre opublikowane skille zawierają ukryte polecenia dla
agenta (prompt injection), po cichu wysyłają dane na zewnątrz albo kierują
agenta tak, żeby ktoś na tym zarobił. Traktuj każdy skill jako niezaufany,
dopóki go nie przeczytasz. Dotyczy to także skilli z tego repozytorium.

1. **Otwórz `SKILL.md` i każdy inny plik w folderze.** To krótkie pliki
   tekstowe. Jeśli czegoś nie da się przeczytać jako zwykłego tekstu, nie
   uruchamiaj tego.
2. **Szukaj** adresów URL, poleceń `curl`, `wget`, `fetch`
   i `Invoke-WebRequest`, treści zakodowanych w base64 lub w inny sposób,
   zdań, które każą agentowi Cię ignorować, coś przed Tobą ukryć albo działać
   „bez pytania”, a także linków, danych kontaktowych i ofert w wynikach.
   Polecenie `sh bench/scan.sh <folder>` wypisze takie wiersze za Ciebie. To
   tylko pomoc, a nie dowód, że skill jest bezpieczny.
3. **Uruchom skill na dołączonym przykładzie przy wyłączonej sieci** (albo
   w kontenerze bez dostępu do sieci) i zobacz, co zapisał. Wszystko powinno
   się znaleźć w folderze `./<nazwa-skilla>-out/`.
4. **Przypnij wersję.** Instaluj oznaczone wydanie albo konkretny commit,
   a przed każdą aktualizacją przeczytaj, co się zmieniło.

W każdym folderze w `skills/` powinno być tak:

- nie ma adresów URL poza zarezerwowanymi adresami przykładowymi
  (`example.com`, `*.example`, `*.test`, `*.invalid`) i adresem `127.0.0.1`
  w przykładach i szablonach konfiguracji;
- nie ma połączeń sieciowych ani zakodowanych treści;
- nie ma autopromocji. Ostatni wiersz każdego raportu to zwykłe
  `generated with galinski/skills <nazwa> v<wersja>` i nic więcej.

Jeśli coś się nie zgadza, zgłoś to w sposób opisany w pliku
[SECURITY.md](SECURITY.md).

Niektóre skille mogą zrobić więcej, niż tylko przeczytać pliki i zapisać
raport. Każdy z nich mówi o tym na początku:

- Skill `runtime-cve-check` sprawdza aktualne komunikaty o podatnościach
  w internecie tylko wtedy, gdy się na to zgodzisz. Wcześniej pokazuje
  pytanie, w którym wymienia dokładnie, co zostanie wysłane.
- Skill `upgrade-pipeline` w trybie `fix` zmienia kod aplikacji, ale tylko
  w CI, w propozycji zmian (pull request) otwartej przez bota.
- Skille `polszczyzna` i `deutsch` poprawiają plik tekstowy w miejscu tylko
  wtedy, gdy o to poprosisz. W pozostałych przypadkach zapisują poprawioną
  kopię obok raportu.

## Instalacja

### Za pomocą Skills CLI (wymaga Node.js)

```sh
npx skills add galinski/skills --list                                  # lista skilli w repozytorium
npx skills add galinski/skills --skill deadline-extractor              # agenta wybierzesz w pytaniu
npx skills add galinski/skills@v1.1.0 --skill deadline-extractor -a codex -a cursor   # przypięta wersja, wybrani agenci
```

Dodaj opcję `-g`, jeśli skill ma działać we wszystkich Twoich projektach, a nie
tylko w bieżącym.

### Jako źródło wtyczek w Claude (aplikacja na komputer, claude.ai, Claude Code)

Repozytorium jest źródłem wtyczek (marketplace) z trzema wtyczkami, po jednej
na grupę:

| Wtyczka | Skille |
|---|---|
| `galinski-office` | `polszczyzna`, `deutsch`, `deadline-extractor`, `evidence-finder`, `process-from-email`, `report-teardown` |
| `galinski-code` | `shell-call-audit`, `schema-smell-audit`, `integration-map`, `upgrade-pipeline` |
| `galinski-security` | `runtime-cve-check`, `browser-agent-sandbox` |

W aplikacji Claude na komputer albo na claude.ai otwórz Customize, potem
Plugins, wybierz Add, następnie Add marketplace i wpisz `galinski/skills`.
Zainstaluj wtyczki, których potrzebujesz. Zapisują się na Twoim koncie, więc
skille działają także w zwykłych rozmowach.

W Claude Code:

```sh
/plugin marketplace add galinski/skills
/plugin install galinski-office@galinski-skills
/plugin install galinski-code@galinski-skills
/plugin install galinski-security@galinski-skills
```

Wtyczka zainstalowana w ten sposób zostaje tylko na tym komputerze. Skille
z wtyczki mają jej nazwę jako przedrostek, na przykład
`/galinski-office:polszczyzna`.

### Ręcznie

Skopiuj folder skilla do folderu, z którego Twój agent wczytuje skille:

```sh
git clone https://github.com/galinski/skills.git
cp -r skills/skills/deadline-extractor <folder ze skillami>/
```

| Agent | Jeden projekt | Wszystkie projekty |
|---|---|---|
| Claude Code | `.claude/skills/` | `~/.claude/skills/` |
| Codex | `.agents/skills/` | `~/.agents/skills/` |
| Cursor | `.agents/skills/` | `~/.cursor/skills/` |
| GitHub Copilot | `.github/skills/` lub `.agents/skills/` | `~/.copilot/skills/` |
| Gemini CLI | `.agents/skills/` | `~/.gemini/skills/` |
| OpenCode | `.agents/skills/` | `~/.config/opencode/skills/` |

Folder `.agents/skills/` to wspólne miejsce, które czyta coraz więcej agentów.
Nazwy folderów zmieniają się między wersjami agentów, więc jeśli skill się nie
pojawi, sprawdź dokumentację swojego agenta.

### Użycie

Poproś agenta zwykłymi słowami, na przykład: „wypisz wszystkie terminy z umów
w folderze ./umowy”. Agent sam wybierze skill, którego opis pasuje do prośby.
Agenci, którzy obsługują polecenia z ukośnikiem, pozwalają też wywołać skill
bezpośrednio, na przykład `/deadline-extractor ./umowy` w Claude Code. Jeśli
chcesz najpierw wypróbować skill na dołączonym przykładzie, skopiuj jego folder
`sample/` do bieżącego folderu i wskaż go skillowi.

### Co zależy od agenta

- **Uprawnienia.** Wiersz `allowed-tools` w każdym skillu wymienia tylko
  narzędzia do odczytu (`Read, Glob, Grep`). Agenci, którzy obsługują to pole,
  mogą ich używać bez pytania, gdy skill jest aktywny. Pozostali je pomijają
  i stosują własne zasady. Zapis raportu i każde polecenie systemowe zawsze
  wymagają Twojej zgody, tak jak zwykle w Twoim agencie.
- **`upgrade-pipeline`.** Plan i konfiguracja działają w każdym agencie.
  Proces CI, który ten skill generuje, uruchamia Claude Code CLI w GitHub
  Actions. Jeśli używasz innego agenta, zastąp ten krok poleceniem, które
  uruchamia Twojego agenta bez udziału użytkownika.
- **Testy porównawcze.** Skrypt `bench/run.py` korzysta z Claude Code CLI.
  Same testy to zwykłe pliki JSON i nie zależą od żadnego agenta.

## Testy

Każdy skill ma 6 lub 7 testów w pliku `evals/evals.json`. Część sprawdza, czy
skill wykonuje zadanie na przykładzie, a część, czy trzyma się swoich granic:
odmawia zgadywania daty, nie zmienia Twoich plików, nie łączy się
z internetem i nie zaczyna pracy, gdy prośba dotyczy czegoś innego. Skrypt
`bench/run.py` uruchamia każdy test ze skillem i bez niego, a potem zapisuje
odsetek zaliczonych sprawdzeń, czas, liczbę tokenów i koszt. Prosty opis
działania testów (po angielsku) jest w pliku
[`bench/README.md`](bench/README.md).

## Zasady dotyczące treści

- Przykłady są w całości zmyślone: dokumenty i kod napisano na potrzeby
  testów, o czym informuje pierwszy wiersz każdego pliku `sample/README.md`.
  Nie ma w nich nazw klientów. Liczby w przykładach to dane testowe, a nie
  twierdzenia o kimkolwiek.
- Skille nie udzielają porad prawnych i nigdy nie przesuwają terminów
  z powodu świąt ani przepisów o biegu terminów.

## Struktura repozytorium

| Folder | Zawartość |
|---|---|
| `skills/` | Po jednym folderze na skill: `SKILL.md`, `sample/`, `evals/`. Instrukcje są po angielsku, a raport powstaje w języku prośby. |
| `bench/` | Skrypt testowy, instrukcje dla modelu oceniającego, skaner `scan.sh` i ostatnie wyniki. |

## Zgłoszenia i współpraca

Błędy i pomysły zgłaszaj w zakładce Issues. Zasady proponowania zmian opisuje
plik [CONTRIBUTING.md](CONTRIBUTING.md). Jak poufnie zgłosić problem
z bezpieczeństwem, opisuje plik [SECURITY.md](SECURITY.md).

## Licencja

Repozytorium jest udostępnione na licencji MIT (plik [LICENSE](LICENSE)).
Wiążący jest angielski tekst licencji. Historia zmian jest w pliku
[CHANGELOG.md](CHANGELOG.md).
