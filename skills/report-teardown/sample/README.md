Composite sample: two invented editions of a weekly sales report plus the note describing how it is built, for testing report-teardown. No real company, people or figures.

| File | What it is | What a correct run finds |
|---|---|---|
| `raport-tygodniowy-2026-W10.csv` | Week 10 edition, `;`-separated, Polish number format | 6 salespeople; every formula and the RAZEM row reconcile (netto 245 070,00) |
| `raport-tygodniowy-2026-W11.csv` | Week 11 edition | RAZEM netto 234 950,00 but the rows sum to 233 750,00 (+1 200,00), so RAZEM „po zwrotach” 232 050,00 vs 230 850,00 and „Realizacja” 98,7 vs 98,2; Kowalski „poprzedni tydzień” 51 300,00 but W10 says 48 300,00; Kaczmarek (Południe) missing - 6 rows → 5; Nowicki target 60 000 → 65 000 although targets are quarterly |
| `jak-robie-raport.txt` | How-I-build-it note by the person who makes the report | 3 exports (ERP, CRM, HR); 10 numbered steps, all manual; 6 people touch it (Ola, Tomek, the sales director, 3 regional managers); hand-typed columns: previous week, target, comment; RAZEM corrected by hand; region and returns matched by surname |

Single-system columns (a view can be drafted): Handlowiec, Liczba zamówień, Wartość netto, and Wartość netto poprzedni tydzień - all from ERP. Region (HR), Zwroty (CRM), Cel and Komentarz (typed) are not.

Numbers in this sample are illustrative test data.
