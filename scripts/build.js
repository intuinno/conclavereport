#!/usr/bin/env node
"use strict";

const fs = require("node:fs");

const required = [
  "bin/_launcher.js",
  "bin/conclave.js",
  "bin/conclavereport.js",
  "package.json",
];

for (const file of required) {
  if (!fs.existsSync(file)) {
    console.error(`Missing required file: ${file}`);
    process.exit(1);
  }
}

console.log("npm launcher build check passed");
