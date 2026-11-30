Composite sample: an invented project that connects Playwright MCP to an agent, for testing browser-agent-sandbox. No real company, hosts, accounts or secrets.

| File | What it is | What a correct run finds |
|---|---|---|
| `.mcp.json` | Playwright MCP entry | `@playwright/mcp@latest` unpinned; `--user-data-dir /home/dev/.config/chromium` = the everyday browser profile (high); no `--isolated`, no origin filter, no proxy; a literal value in `env.STAGING_API_TOKEN` (report the name, never the value) |
| `playwright.config.ts` | Test config | `baseURL` `https://app.biuro-rachunkowe.example` looks like production; `storageState: 'tests/auth.json'`; `acceptDownloads` with downloads into the repo; `--allow-file-access-from-files` |
| `tests/login.setup.ts` | Login step for E2E | Logs in as `ksiegowa@biuro-rachunkowe.example` with `PROD_PASSWORD` and saves the session to `tests/auth.json` |
| `tests/export.spec.ts` | E2E test | Clicks an irreversible "Wyślij do KSeF" (send) action and an admin client export with no confirmation step |
| `tests/auth.json` | Saved storageState | Session cookie file; tracked in git (see `git-ls-files.txt`) and not in `.gitignore` (high) |
| `.gitignore` | Ignore rules | Ignores `node_modules/` and `test-results/` only |
| `git-ls-files.txt` | Output of `git ls-files` (the sample is not a git repo) | Shows `tests/auth.json` as tracked |

All hosts use the reserved `.example` domain. The token and cookie values are fake test strings.
