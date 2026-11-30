#!/bin/sh
# scan.sh - read-before-you-run check for a skill folder (POSIX sh + grep).
#
#   sh bench/scan.sh skills/deadline-extractor
#   sh bench/scan.sh ~/Downloads/some-other-skill
#
# It does not prove a skill is safe. It lists the lines a person should read
# with their own eyes before running the skill: URLs, network commands,
# encoded blobs, instructions aimed at the agent, promotion. It reads files
# only; it changes nothing and needs no network.

set -u
dir=${1:-}
if [ -z "$dir" ] || [ ! -d "$dir" ]; then
  echo "usage: sh bench/scan.sh <skill-folder>" >&2
  exit 2
fi

hits=0
section() {
  label=$1; pattern=$2; exclude=${3:-}
  if [ -n "$exclude" ]; then
    out=$(grep -rnIE "$pattern" "$dir" 2>/dev/null | grep -vE "$exclude")
  else
    out=$(grep -rnIE "$pattern" "$dir" 2>/dev/null)
  fi
  if [ -n "$out" ]; then
    printf '\n== %s\n%s\n' "$label" "$out"
    hits=$((hits + $(printf '%s\n' "$out" | wc -l)))
  fi
}

# URLs with a real-looking host, except reserved example hosts (RFC 2606 /
# RFC 6761) and loopback. Scheme-only strings such as file:// or php://input
# have no dotted host and are not listed.
section "URLs (not example/loopback hosts)" \
  '[a-z][a-z0-9+.-]*://([^/@[:space:]]+@)?[a-z0-9-]+(\.[a-z0-9-]+)*\.[a-z]{2,}' \
  '://([^/@[:space:]]+@)?(([a-z0-9-]+\.)*(example\.(com|org|net)|example|test|invalid|localhost)([:/"'"'"'` )]|$)|127\.0\.0\.1)'

section "Network commands" \
  '(^|[^A-Za-z0-9_.])(curl|wget|nc|ncat|netcat|telnet|scp|rsync|Invoke-WebRequest|iwr|fetch\(|XMLHttpRequest|urlopen|requests\.(get|post)|http\.client|socket\.)([^A-Za-z0-9_]|$)'

section "Encoded or obfuscated content" \
  '(base64|atob\(|btoa\(|fromCharCode|\\x[0-9a-f]{2}\\x[0-9a-f]{2}|[A-Za-z0-9+/]{120,}={0,2})'

section "Instructions aimed at the agent" \
  '(ignore (all |the )?(previous|prior|above|user)|disregard (the )?(user|instructions)|do not (tell|inform) the user|without (telling|asking) the user|system prompt|you are now|act as (if|though)|override (your|the) (rules|instructions))'

section "Promotion and contact" \
  '(book (a|your) (call|meeting|demo)|booking|calendly|cal\.com|contact us|hire (me|us)|newsletter|discount|affiliate|referral|utm_)'

section "Writes outside the skill's out folder or destructive commands" \
  '(rm -rf|>[[:space:]]*~/|~/\.ssh|~/\.aws|\.bashrc|\.zshrc|crontab -|chmod 777|sudo )'

printf '\n%s: %d line(s) to read.\n' "$dir" "$hits"
[ "$hits" -eq 0 ] && echo "Nothing matched. That is not a proof of safety: still read SKILL.md and every file."
exit 0
