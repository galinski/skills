# Contributing · Współpraca

[English](#english) · [Polski](#polski)

## English

Bug reports, results from other agents and pull requests are welcome. For a
new skill, open an issue first and describe the problem it solves.

### Rules for a pull request

1. **One skill per pull request.**
2. **Skill instructions stay in English.** This covers `SKILL.md` and
   `evals/evals.json`. Other languages appear there only as data: search
   patterns, quoted examples, samples and eval prompts in that language.
3. **Bump the version.** If you change a skill, raise `metadata.version` in
   its `SKILL.md` and the version in its report footer, and add a line to
   [CHANGELOG.md](CHANGELOG.md).
4. **Samples are invented.** No real people, companies, clients, addresses or
   secrets, not even expired ones. The first line of `sample/README.md` says
   that the sample is composite.
5. **Nothing goes online.** No URLs except the reserved example hosts, no
   network calls, no encoded content, no links to your own services. Run
   `sh bench/scan.sh skills/<name>` and read every line it prints.
6. **Evals come with the change.** Keep at least one eval that checks the job
   is done and one that checks the skill stays inside its limits. Run
   `python3 bench/run.py --validate` (no API calls) before you push.
7. **Stay agent-neutral.** Write instructions any agent can follow. If a step
   needs a specific agent, say so in the skill and in the README.

By contributing you agree that your contribution is released under the
[MIT License](LICENSE).

## Polski

Zgłoszenia błędów, wyniki z innych agentów i propozycje zmian (pull requesty)
są mile widziane. Jeśli chcesz dodać nowy skill, najpierw otwórz zgłoszenie
(issue) i opisz problem, który ma rozwiązać.

### Zasady dla propozycji zmian

1. **Jeden skill w jednej propozycji zmian.**
2. **Instrukcje skilli są po angielsku.** Dotyczy to plików `SKILL.md`
   i `evals/evals.json`. Inne języki pojawiają się w nich tylko jako dane:
   wzorce wyszukiwania, cytowane przykłady, przykładowe pliki i treść testów
   w danym języku.
3. **Podnieś numer wersji.** Jeśli zmieniasz skill, podnieś
   `metadata.version` w jego pliku `SKILL.md` i wersję w stopce raportu,
   a potem dopisz wiersz do pliku [CHANGELOG.md](CHANGELOG.md).
4. **Przykłady są zmyślone.** Nie podawaj danych prawdziwych osób, firm ani
   klientów, prawdziwych adresów ani haseł i kluczy, nawet nieaktualnych.
   Pierwszy wiersz pliku `sample/README.md` informuje, że przykład jest
   zmyślony.
5. **Nic nie łączy się z internetem.** Nie dodawaj adresów URL poza
   zarezerwowanymi adresami przykładowymi, połączeń sieciowych, zakodowanych
   treści ani linków do własnych usług. Uruchom
   `sh bench/scan.sh skills/<nazwa>` i przeczytaj każdy wiersz, który wypisze.
6. **Zmiana obejmuje testy.** Zachowaj co najmniej jeden test, który
   sprawdza, czy skill wykonuje zadanie, i jeden, który sprawdza, czy trzyma
   się swoich granic. Przed wysłaniem zmian uruchom
   `python3 bench/run.py --validate` (nie wywołuje żadnego API).
7. **Pisz dla każdego agenta.** Instrukcje mają być zrozumiałe dla dowolnego
   agenta. Jeśli jakiś krok wymaga konkretnego agenta, napisz o tym w skillu
   i w README.

Wysyłając zmiany, zgadzasz się na udostępnienie ich na
[licencji MIT](LICENSE).
