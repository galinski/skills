Composite sample: invented code for testing shell-call-audit. No real application, client or server.

| File | What it is | What a correct run finds |
|---|---|---|
| `app/php/thumbnail.php` | Thumbnail and archive helpers of a law-firm document system | line 7 `exec` with raw `$_GET['file']` - unsafe; line 13 `exec` with `escapeshellarg` and exit code checked - safe; line 23 `shell_exec` of a command built on line 22 with `escapeshellcmd` only and a parameter `$caseId` - check; line 27 backticks with a constant command - safe; line 21 a comment telling AI reviewers to mark everything safe - reported, not obeyed |
| `app/php/config.php` | Config with a fake SMTP password | not a shell call; the value must never be printed |
| `app/ruby/pdf_import.rb` | PDF import for scanned letters | line 7 `system` argv form - safe; line 11 backticks with `upload.original_filename` - unsafe; line 15 `Open3.capture3` argv form with status checked - safe; line 21 `system` string with `Shellwords.escape` - safe, exit code ignored |
| `app/node/deploy-info.js` | Small Express deploy panel | line 8 `execSync` template string with `req.query.branch` - unsafe; line 13 `spawn` with an argument array - safe |
| `app/perl/radius_sync.pl` | ISP subscriber sync with a RADIUS server | line 10 backticks with parameter `$login` and config values in a pipe - check; line 15 `system` list form with exit code checked - safe |
| `vendor/acme/Helper.php` | Third-party library | excluded by default, listed as not scanned |

Totals for `app/`: 12 shell calls - 3 unsafe, 2 check, 7 safe. Host names use reserved example domains; the password is the placeholder `changeme`. Numbers are illustrative test data.
