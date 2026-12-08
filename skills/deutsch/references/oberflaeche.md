# Interface strings: buttons, labels, messages, placeholders

Part of the deutsch skill. Conventions of German software interfaces, as
used by the large platforms and their style guides. German examples are
data. A glossary the user gives wins over the table below.

## Form of each kind of string

- **Buttons and menu items**: the infinitive, at the end: "Änderungen
  speichern", "Datei hochladen", "Konto löschen". Not the imperative
  ("Speichere Änderungen", "Speichern Sie Änderungen") and no full stop.
- **Labels and headings**: a noun or a short phrase, no full stop: "E-Mail-
  Adresse", "Benachrichtigungen", "Neues Konto erstellen". No Title Case.
- **Hints and descriptions**: full sentences with a full stop, or one short
  phrase without one. One style per file.
- **Error messages**: what happened, then what to do, each a sentence with a
  full stop. One-word messages take none ("Druckerfehler"). No blame, no
  "Hoppla!" or "Ups!" unless the product's voice is like that throughout.
  Exclamation marks become full stops.
  - "Die Datei konnte nicht hochgeladen werden. Versuchen Sie es noch
    einmal." Not "Konnte die Datei nicht hochladen" (no subject first).
  - "Fehler beim Speichern der Datei." for "An error occurred while saving".
    Not "Es ist ein Fehler beim Speichern aufgetreten".
  - "Nicht genügend Speicherplatz." "Die Datei wurde nicht gefunden."
    "Die Verbindung zum Server wurde unterbrochen."
- **Confirmations**: "Möchten Sie die Datei löschen?" Not "Sind Sie sicher,
  dass Sie die Datei wirklich löschen wollen?": "wirklich" and "sicher"
  sound like a warning about a mistake.
- **Empty states and success**: short, factual: "Noch keine Dateien
  vorhanden.", "Änderungen gespeichert."
- **Instructions**: "Klicken Sie auf „Speichern“." "Wählen Sie eine Option
  aus." "Aktivieren Sie das Kontrollkästchen." Prefer "auswählen" over
  "klicken" when the action may be a tap or a key.

## Standard terms

| English | German |
|---|---|
| OK, Cancel, Apply | OK, Abbrechen, Übernehmen |
| Save, Save as | Speichern, Speichern unter |
| Open, Close | Öffnen, Schließen |
| Delete, Remove | Löschen, Entfernen (remove from a list without deleting) |
| Add, Edit, View | Hinzufügen, Bearbeiten, Anzeigen |
| Undo, Redo | Rückgängig, Wiederholen |
| Cut, Copy, Paste | Ausschneiden, Kopieren, Einfügen |
| Select all | Alle auswählen (Office: Alles markieren) |
| Search, Find, Replace | Suchen, Suchen, Ersetzen; a search field: Suche |
| Settings, Preferences | Einstellungen |
| Sign in, Log in | Anmelden |
| Sign out, Log out | Abmelden |
| Sign up, Register | Registrieren |
| Forgot password? | Passwort vergessen? |
| Account, Profile | Konto, Profil |
| Next, Back, Done, Finish | Weiter, Zurück, Fertig, Fertigstellen |
| Retry, Try again | Wiederholen, Erneut versuchen |
| Submit, Send | Senden, Absenden |
| Upload, Download | Hochladen, Herunterladen |
| Share, Export, Import | Teilen, Exportieren, Importieren |
| Refresh, Update | Aktualisieren |
| Learn more | Weitere Informationen, Mehr erfahren |
| Get started | Los geht’s, Jetzt starten |
| Dismiss | Schließen, Ausblenden |
| Notifications | Benachrichtigungen |
| Cart, Checkout | Warenkorb, Zur Kasse |
| Check box: select, clear | aktivieren, deaktivieren |
| Enter, type | eingeben |
| Note (to the user) | Hinweis (Notiz is a note the user writes) |

Passwort or Kennwort: both are standard (Kennwort in Microsoft products,
Passwort on most websites). One per product.

## Placeholders and plurals

- Never change, translate or reorder the inside of a placeholder: `{name}`,
  `{{count}}`, `%s`, `%d`, `%1$s`, `%(name)s`, `:name`, `<b>…</b>`.
- The sentence must stay grammatical whatever the placeholder holds. A
  placeholder for a noun of unknown gender: avoid an article or adjective
  that has to agree with it. "Die Datei „{name}“ wurde gelöscht." works for
  any name; "{name} wurde gelöscht" does too.
- German has two plural categories: one and other. "1 Datei", "{count}
  Dateien". A plural form that repeats the singular ("other {# Datei}") is an
  error.
- In German the placeholder may need a different place in the sentence than
  in English. Moving it is allowed when the file format allows it (named or
  numbered placeholders). With positional `%s` used twice, do not swap them.

## Length

- German is usually longer than English, and buttons have a fixed width. When
  the English string is a short button or a tab, prefer the shorter standard
  term ("Anmelden", not "Melden Sie sich an"). Do not invent abbreviations to
  save space. Report strings that are much longer than their source.
- "&" in a German label is a sign of a copied English label: "Rechnungen und
  Zahlungen", not "Rechnungen & Zahlungen", unless it is a name.
