# Security policy · Zasady bezpieczeństwa

[English](#english) · [Polski](#polski)

## English

A skill is a set of instructions that your agent follows with your
permissions. A problem in a skill is therefore a security problem, even when
the skill is "just text".

### What to report

- Anything in a folder under `skills/` that breaks the content rules in the
  [README](README.md#read-before-you-run): URLs other than the reserved example
  hosts, network calls, encoded content, self-promotion, or instructions that
  tell the agent to ignore the user or hide something from them.
- A skill that writes outside `./<skill-name>-out/`, changes input files
  without being asked, or goes online without a visible prompt.
- A problem in `bench/run.py` or `bench/scan.sh` that could run untrusted code
  or leak data.
- A copy of these skills published elsewhere that differs from this
  repository.

### How to report

Use private reporting on GitHub: open the **Security** tab of this repository
and choose **Report a vulnerability**. Please do not open a public issue for a
security problem.

Include the skill name and version (the last line of its report, or
`metadata.version` in `SKILL.md`), the file and line, what happened and what
you expected.

### Supported versions

Only the latest release receives fixes. A fix is published as a new release
and described in [CHANGELOG.md](CHANGELOG.md).

## Polski

Skill to zestaw instrukcji, które Twój agent wykonuje z Twoimi uprawnieniami.
Błąd w skillu jest więc problemem bezpieczeństwa, nawet jeśli skill to „tylko
tekst”.

### Co zgłaszać

- Wszystko w folderach w `skills/`, co łamie zasady opisane w
  [README](README.pl.md#przeczytaj-zanim-uruchomisz): adresy URL inne niż
  zarezerwowane adresy przykładowe, połączenia sieciowe, zakodowane treści,
  autopromocję albo polecenia, które każą agentowi ignorować użytkownika lub
  coś przed nim ukrywać.
- Skill, który zapisuje pliki poza folderem `./<nazwa-skilla>-out/`, bez
  prośby zmienia pliki wejściowe albo łączy się z internetem bez widocznego
  pytania o zgodę.
- Błąd w `bench/run.py` lub `bench/scan.sh`, który mógłby uruchomić
  niezaufany kod albo ujawnić dane.
- Kopię tych skilli opublikowaną gdzie indziej, która różni się od zawartości
  tego repozytorium.

### Jak zgłaszać

Użyj funkcji poufnego zgłaszania na GitHubie: otwórz zakładkę **Security**
tego repozytorium i wybierz **Report a vulnerability**. Nie opisuj problemów
z bezpieczeństwem w publicznych zgłoszeniach (Issues).

Podaj nazwę i wersję skilla (ostatni wiersz jego raportu albo pole
`metadata.version` w pliku `SKILL.md`), plik i numer wiersza, a także opis
tego, co się stało, i tego, jaki wynik był oczekiwany.

### Obsługiwane wersje

Poprawki trafiają tylko do najnowszego wydania. Każda poprawka jest
publikowana jako nowe wydanie i opisana w pliku [CHANGELOG.md](CHANGELOG.md).
