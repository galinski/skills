Composite sample: an invented Rails application's manifests and CI, for testing upgrade-pipeline. No real company or code.

| File | What it is | What a correct run finds |
|---|---|---|
| `.ruby-version`, `Gemfile`, `Gemfile.lock` | Ruby 3.0.6, Rails 6.1.7.10, sidekiq 6.5.12, pg 1.5.9 | Ruby 3.0 and Rails 6.1 are past end of life; sidekiq 6 → 7 is a separate major step |
| `eol.md` | EOL and compatibility table supplied by the user | Lets the plan run offline. Ruby 3.3 needs Rails 7.1 or later, so Ruby cannot reach 3.3 before Rails does; Rails 8.0 is already past EOL on the run date, so the target is Rails 8.1 on Ruby 3.3 |
| `.github/workflows/ci.yml` | CI running `bundle exec rspec` on pull requests | CI exists |
| `coverage/.last_run.json` | SimpleCov summary | 71.4% line coverage: readiness `warn` |
| `files.txt` | `git ls-files` excerpt | Specs under `spec/`, migrations under `db/migrate/`, no `renovate.json` or `.github/dependabot.yml`, no contract tests |
| `spec/services/ksef/client_spec.rb` | Spec of the KSeF integration client | Uses `stub_request` (WebMock) only: not a contract test |

Versions and dates in `eol.md` are fixture values for this sample; verify real ones against each project's maintenance policy. The gem source points at a reserved example host.
