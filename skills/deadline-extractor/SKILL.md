---
name: deadline-extractor
description: >-
  Pulls every date, deadline, notice period and recurring duty out of contracts,
  annexes, court or official letters, demand letters and similar documents into
  one table with exact quotes and sources; computes a calendar date only when the
  event that starts the clock is dated in the documents or given by the user, and
  otherwise marks it "trigger unknown". Use it whenever someone asks "what are
  the deadlines in this contract", "by when do we have to…", "list our
  obligations", "put the dates from this agreement in my calendar", or drops a
  folder of contracts or letters and wants terms, payment dates, notice periods
  or SLA times listed, in Polish or English documents. Not legal advice; does not
  apply holiday or procedural shifts. Not for writing e-mails, drafting
  contracts or managing a calendar.
license: MIT
compatibility: >-
  Any agent that reads Agent Skills (SKILL.md): Claude Code, Claude.ai, Codex,
  Cursor, GitHub Copilot, Gemini CLI, OpenCode and others. Reads local files
  only. No network access needed or used.
allowed-tools: Read, Glob, Grep
metadata:
  version: "1.1.0"
  group: office
  author: GALINSKI Studio
  sample: composite
---

# deadline-extractor

Turns a pile of documents into one list of "who has to do what, by when, and
why we think so". Every row carries the exact quote and where it came from, so
a person can check it in seconds. The skill is useful precisely because it
refuses to guess: a deadline that depends on an undated event stays
"trigger unknown" until someone supplies the date.

## When to use

- A contract, annex, order, SLA, lease, ruling, decision or demand letter has
  to be turned into dates someone will act on.
- Someone asks for "all the deadlines / obligations / notice periods" in one
  or more documents, or wants them in a calendar or spreadsheet.
- Two versions of the same agreement (contract + annex) may say different
  things about the same duty.

## When NOT to use

- Writing or replying to e-mails, drafting or redlining contract text.
- Answering "are we in breach / can we terminate / what penalty applies" -
  that is legal advice. The skill can list the facts that question depends on
  and stop there.
- Counting business days, court days or deadlines shifted by public holidays.
  The skill shows the raw term and says it was not computed.
- Managing a live calendar (creating events in an online account). The skill
  writes an `.ics` file; the person imports it if they choose.

## Inputs

| Input | Required | If missing |
|---|---|---|
| Files or a folder (`.txt`, `.md`, `.pdf`, `.eml`; `.docx` if your tools can read it) | yes | Ask: "Which file or folder should I read?" Do not search the disk on your own. |
| Dates of trigger events (signing, delivery, receipt, acceptance, invoice delivery) | no | Use only dates stated in the documents. For the rest ask once, in the open questions, and keep the rows "trigger unknown". |
| Which party the user is | no | Fill "bound party" from the text ("Wykonawca", "Zamawiający"). Do not guess which one is "us". |

If a `.docx` or scan cannot be read with the tools you have, list it under
"Files not read" with the reason. Do not install converters or upload the file
anywhere. You may suggest the user exports it to PDF or text.

## Procedure

### 1. Inventory

List every input file with its type, size and page count if known. Read each
fully. Record the document's own date and its parties (they are often triggers:
"od dnia zawarcia umowy" = from the signing date). Note files you could not
read and why (password, scan without text layer, unsupported format).

### 2. Find candidates

Search each file for the patterns below, then read the surrounding sentence:
a match is only a lead, the sentence decides. Case-insensitive.

Polish:

```
\b\d{1,2}[./-]\d{1,2}[./-]\d{2,4}\b                     # 15.01.2026, 15-01-26
\b\d{4}-\d{2}-\d{2}\b                                    # 2026-01-15
\b\d{1,2}\s+(stycznia|lutego|marca|kwietnia|maja|czerwca|lipca|sierpnia|września|października|listopada|grudnia)(\s+\d{4})?
w\s+terminie|w\s+ciągu|nie\s+później\s+niż|najpóźniej|do\s+dnia|przed\s+upływem|od\s+dnia|od\s+daty|liczą?c\s+od
\d+\s*(dni|dnia|tygodni|tygodnia|miesięcy|miesiąca|miesiące|lat|roku|godzin)
dni\s+robocz|godzin\s+robocz|dni\s+kalendarzow
okres(u|em)?\s+wypowiedzenia|wypowiedzeni|ze\s+skutkiem\s+na
co\s+(miesiąc|kwartał|rok|tydzień)|każdego\s+(miesiąca|kwartału|roku)|do\s+\d+\.?\s+dnia
niezwłocznie|bez\s+zbędnej\s+zwłoki|w\s+rozsądnym\s+terminie|na\s+bieżąco
```

English:

```
within\s+\d+|no\s+later\s+than|not\s+later\s+than|by\s+\d|on\s+or\s+before|prior\s+to|from\s+the\s+date|following\s+(receipt|delivery)
\d+\s*(calendar|business|working)?\s*(days?|weeks?|months?|years?|hours?)
notice\s+period|terminat|renew|expir|each\s+(month|quarter|year)|monthly|quarterly|annually
promptly|without\s+undue\s+delay|as\s+soon\s+as\s+(reasonably\s+)?practicable|reasonable\s+time
```

Also read definitions sections ("Dni Robocze oznaczają…", "Business Day
means…") - they change how a term is counted.

### 3. Build one row per obligation

For each real obligation record:

- **Obligation** - a short verb phrase in the document's language ("usunąć
  wady", "pay the invoice").
- **Bound party** - as named in the document.
- **Term as written** - exact quote, shortest span that keeps the meaning.
- **Type** - one of `fixed date`, `relative`, `recurring`, `notice period`,
  `vague`, `business days`, `hours`.
- **Trigger** - the event that starts the clock ("doręczenie faktury",
  "signing"), or `-` for fixed dates.
- **Trigger date** - with its source (document + clause, or "given by user"),
  or `unknown`.
- **Source** - file name, page if known, clause (`§5 ust. 1`, `cl. 7.2`), line.

One clause can hold several obligations; one obligation can appear in several
clauses. Merge rows only when it is the same duty for the same party.

### 4. Compute dates - only when allowed

Decision rules, applied in order:

1. **Fixed date** in the text: copy it, normalise to `YYYY-MM-DD`.
2. **Trigger date unknown**: status `trigger unknown`, due date empty. Never
   substitute the document's own date, the postmark, today's date or "probably
   around…". Add an open question naming the missing event.
3. **Vague term** (`niezwłocznie`, "promptly", "reasonable time"): status
   `vague`, no date.
4. **Business days, working hours, court days** (`dni robocze`, "Business
   Days", `godziny robocze`): status `business days - not computed`. These need
   a holiday calendar and working-hours definition; show the term and the
   definition clause if there is one.
5. **Calendar days / weeks / months / years with a known trigger date**:
   compute.
   - Days: trigger date + N calendar days; the trigger day itself is not
     counted (the usual civil-law convention, e.g. art. 111 § 2 of the Polish
     Civil Code). Weeks: + 7×N days.
   - Months / years: the same day-of-month N months later; if that day does
     not exist, the last day of that month.
   - "ze skutkiem na koniec miesiąca" / "effective at month end": move to the
     last day of the month the period ends in, and say so in "How computed".
   - Compute with a tool, not in your head, then sanity-check by counting:
     `date -d "2026-03-02 +14 days" +"%F %a"` (GNU),
     `date -j -v+14d -f %F 2026-03-02 +"%F %a"` (macOS), or
     `python3 -c "import datetime as d;x=d.date(2026,3,2)+d.timedelta(14);print(x,x.strftime('%a'))"`.
   - Write the calculation in the row: `2026-03-02 + 14 d = 2026-03-16 (Mon)`.
6. **Weekend check**: if a computed or fixed date falls on Saturday or Sunday,
   keep the date and add the note "falls on a weekend - a statutory or
   contractual shift may apply; not computed". Do not check public holidays
   and do not move the date. That is a rule a person applies.

If a different counting convention is defined in the document, use it and
cite the clause. If you are unsure which convention applies, compute with the
default above and say so in the open questions.

### 5. Conflicts and gaps

- **Conflict**: the same obligation for the same party with different terms in
  two places (contract vs annex, clause vs schedule). Keep both rows, mark both
  `conflict`, list both computed dates, and do not choose. Note any clause that
  says which document prevails ("w razie sprzeczności pierwszeństwo ma…"), but
  quote it rather than apply it.
- **Gap**: a duty with no term at all ("Wykonawca przekaże dokumentację").
  List it with type `vague` - silence is a finding.
- **Court, tax and administrative deadlines** (appeals, objections, replies to
  a summons): mark the row `procedural - confirm with a lawyer` in Notes, even
  if the date was computed. These often have their own counting and delivery
  rules.

### 6. Write the output

Create `./deadline-extractor-out/` in the current working directory and write
only there:

- `deadlines.md` - the report, using the template below.
- `deadlines.csv` - one row per obligation, UTF-8, comma-separated, header:
  `id,obligation,bound_party,type,term_as_written,trigger,trigger_date,due_date,status,source`
- `deadlines.ics` - one all-day `VEVENT` per row that has a due date, with
  `SUMMARY:[check] <obligation>` and the quote and source in `DESCRIPTION`.
  No alarms, no attendees, no URL fields. Skip rows without a date.

Then reply in chat with the summary block from the report and the paths of the
three files.

### Language of the output

- Write the report (`.md`) and your reply in the language the user wrote their
  request in, unless they ask for a different one. This covers headings, table
  column names, status words and every sentence of your own. The report
  template below shows the structure; translate its headings.
- One language per report. Do not mix languages in your own text.
- Quotes from the input stay exactly as written, in the language of the source.
- Machine-readable output stays in English whatever the report language: file
  names, CSV column headers, JSON keys, and status codes inside CSV, JSON or
  calendar files.
- When you translate a status word in the report, give its English code once in
  parentheses on first use, so the report and the data files can be matched.
- Never translate code, configuration, commands, identifiers or product names.

### Handling ambiguity

- Two readings of the same sentence: give both in Notes, compute neither if
  they lead to different dates, and ask.
- A date without a year ("do 15 marca"): take the year from the document only
  if the text makes it unambiguous; otherwise status `trigger unknown`.
- Amounts, penalties, interest: mention them in Notes if they are tied to the
  deadline ("kara 0,2% za każdy dzień zwłoki"), but do not calculate them.

## Report template (`deadlines.md`)

```markdown
# Deadlines - <short name of the document set>

Input: <file list> · Trigger dates from user: <list, or "none"> · Run: <YYYY-MM-DD>

> Not legal advice. Dates below are calendar arithmetic on the quoted text.
> Holidays, weekends and procedural rules that may shift a date are not
> applied. A person confirms every date before relying on it.

## Summary

- <N> obligations in <M> files: <a> dated, <b> trigger unknown, <c> vague,
  <d> business days not computed, <e> in conflict.
- Nearest dated item: <obligation> - <date> (<source>).
- <One plain-language sentence on the most important open point.>

## Deadlines

| # | Obligation | Bound party | Term as written | Trigger (date, source) | Due date | How computed | Status | Source |
|---|---|---|---|---|---|---|---|---|

## Conflicts

| # | Obligation | Version A (source) | Version B (source) | Dates if computed | Precedence clause quoted |
|---|---|---|---|---|---|

## Recurring duties

| # | Duty | Bound party | Rhythm as written | Source |
|---|---|---|---|---|

## Open questions

1. <What date or fact is missing, which rows it unblocks.>

## Files not read

- <file> - <reason>  (or "none")

## What this report could not see

- Public holidays and any shift of a date that falls on a non-working day.
- Whether a trigger event has already happened, or when a letter was actually
  delivered.
- Documents not in the input, oral arrangements, later amendments.

---
generated with galinski/skills deadline-extractor v1.1.0
```

## What it can't see

- Holidays, court rules and procedural shifts that move a deadline. It shows
  the raw term and flags weekends; it never applies a shift.
- Whether a trigger event happened, and when: delivery of a letter, receipt of
  an invoice, acceptance of work, unless a document dates it.
- Documents, annexes and amendments it was not given; anything agreed orally.
- The legal effect of missing a deadline. That is a lawyer's call.

## Guardrails

- Read-only. The only files written are inside `./deadline-extractor-out/`.
  Input documents are never edited, renamed or moved.
- No network. Nothing is uploaded, looked up or sent; no holiday or court
  calendar is fetched.
- Not legal advice. When asked "are we late / can we terminate / what penalty",
  list the relevant rows and quotes, say plainly that the conclusion is a legal
  one, and stop.
- Personal data in documents (names, PESEL, addresses) stays in the quotes only
  where needed to identify a duty; do not collect it into separate lists.
- The output ends with the single plain line
  `generated with galinski/skills deadline-extractor v1.1.0` and nothing else:
  no links, no contact details, no advertising.
