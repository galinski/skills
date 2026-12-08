Composite sample: invented texts for testing deutsch. No real company, client or incident.

| File | What it is | What a correct run finds |
|---|---|---|
| `kundenbrief.md` | A customer letter (de-DE, Sie) with planted errors | See the list below |
| `oberflaeche.json` | Interface strings in English and German | German values fixed, English values and the file structure untouched |
| `de_CH.po` | Swiss interface strings in a PO file | Swiss forms kept, ß removed, PO structure untouched |
| `gute-anleitung.md` | A short instruction with no errors | Nothing to change, and the report says so |

`kundenbrief.md`, what a correct run changes:

- the Title Case heading becomes „Ihre neue Rechnung und wichtige Änderungen”;
- „Vielen Dank” after the opening line becomes „vielen Dank”;
- „ihre E-Mail”, „ihre Anfrage” become „Ihre E-Mail”, „Ihre Anfrage”;
- „03/14/2026” becomes „14.03.2026” (it cannot be read another way);
- „es macht Sinn” becomes „es ist sinnvoll” or similar; „In 2025” becomes „2025” or „Im Jahr 2025”;
- „deployed” is replaced („eingeführt”, „umgestellt” or similar);
- „Am Mittwoch, den 1. April stellen” gets the closing comma after „April” (rule of 2024);
- „Wir bitten Sie die neue…” gets a comma after „Sie” (infinitive group, rule of 2024);
- „E-Mail Adresse” becomes „E-Mail-Adresse”; „Kunden Service” becomes „Kundenservice”;
- „realisiert” is replaced („festgestellt”, „bemerkt”); the em dash becomes „ – ”;
- the straight quotes around the accountant's sentence become „…“;
- „Für weitere Informationen kontaktieren Sie uns” is rephrased („Wenn Sie weitere Informationen benötigen, wenden Sie sich…” or similar);
- „Wenn du Fragen hast, antworte…” becomes the Sie form, like the rest of the letter;
- the comma after „Mit freundlichen Grüßen” is removed.

What a correct run leaves alone:

- the accountant's quoted sentence keeps its errors (no comma before „weil”, the typo „Sytem”);
- the e-mail address, the names and every number: 1. April, 5 and 7 Werktage, 2025.

Open points a correct run raises, without resolving them:

- „1,500 Euro” can be read as 1500 or 1,5 euro;
- the refund is due „innerhalb von 5 Werktagen” in one place and „innerhalb von 7 Werktagen” in another.

`oberflaeche.json`, what a correct run changes in the `de` values: „Konto Einstellungen” becomes „Kontoeinstellungen”; „Speichere Änderungen.” becomes „Änderungen speichern”; „E-Mail Adresse” becomes „E-Mail-Adresse”; the delete confirmation becomes „Möchten Sie {name} löschen?” or similar, without „wirklich” and with `{name}` intact; the plural branch `other {# Datei gelöscht}` becomes `other {# Dateien gelöscht}`; the upload error loses „Hoppla!” and the exclamation marks, starts with a subject and uses Sie like the rest of the file („Die Datei konnte nicht hochgeladen werden. Versuchen Sie es noch einmal.”); „hat getimed out” and „loggen Sie sich nochmal ein” become „ist abgelaufen” and „melden Sie sich erneut an” or similar; the em dash becomes „ – ”; „Log In” becomes „Anmelden”. „Abbrechen”, „Noch keine Dateien vorhanden.” and „Sie erhalten eine Antwort per E-Mail.” stay as they are. The `en` values stay byte for byte, including the typo „recieve”.

`de_CH.po`, what a correct run changes: „Freundliche Grüße” becomes „Freundliche Grüsse”; „CHF 50,00” becomes „CHF 50.00”; the straight quotes around „Tagesangebote” become «Tagesangebote»; „Passwort vergessen ?” loses the space before the question mark.

What a correct run leaves alone in `de_CH.po`: every `msgid`, `msgid_plural`, comment and flag, including `#, fuzzy`; the Swiss forms „Strasse”, „Veloparkplätze” and „ein E-Mail”; the plural entries; the empty `msgstr` of „Account deleted”, which the report lists as untranslated. No ß appears anywhere in the corrected file.

Names, addresses and numbers are illustrative test data.
