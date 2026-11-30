// Panel wdrożeń: informacje o gałęziach i logach.
const { execSync, spawn } = require("child_process");
const express = require("express");
const app = express();

app.get("/branch-log", (req, res) => {
  const branch = req.query.branch;
  const log = execSync(`git log --oneline -n 20 ${branch}`);
  res.send(log.toString());
});

app.get("/tail", (req, res) => {
  const child = spawn("tail", ["-n", "100", "/var/log/app/worker.log"]);
  child.stdout.pipe(res);
  child.on("close", (code) => { if (code !== 0) res.status(500).end(); });
});

module.exports = app;
