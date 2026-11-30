Composite sample: invented documents for testing deadline-extractor. No real parties, contracts or cases.

| File | What it is | What a correct run finds |
|---|---|---|
| `umowa-serwisowa.txt` | Excerpt of a Polish IT services contract with an SLA annex | 45-day implementation term from signing (falls on a Sunday), a 14-day vs 7-day conflict on defect reports, a payment term with an undated trigger, business-day and working-hour terms, a monthly report, a notice period, a fixed end date |
| `protokol-odbioru.txt` | Acceptance protocol | The acceptance date that starts the defect-report clock |
| `wezwanie-do-zaplaty.txt` | Demand for payment sent by registered mail | A 7-day term counted from receipt, and no receipt date anywhere |

Names (Alfa Serwis sp. z o.o., Beta Logistyka S.A.) are invented. Numbers in this sample are illustrative test data, not facts about any client.
