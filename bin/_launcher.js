#!/usr/bin/env node
"use strict";

const { spawnSync } = require("node:child_process");
const fs = require("node:fs");
const path = require("node:path");

function detectPython() {
  const localVenv = path.join(process.cwd(), ".venv", "bin", "python");
  if (fs.existsSync(localVenv)) {
    return localVenv;
  }

  if (process.env.CONCLAVE_PYTHON && process.env.CONCLAVE_PYTHON.trim()) {
    return process.env.CONCLAVE_PYTHON.trim();
  }

  const candidates = ["python3", "python"];
  for (const candidate of candidates) {
    const check = spawnSync(candidate, ["--version"], { stdio: "ignore" });
    if (check.status === 0) {
      return candidate;
    }
  }
  return null;
}

function runCommand(command, args, options = {}) {
  return spawnSync(command, args, {
    stdio: options.stdio || "inherit",
    env: process.env,
  });
}

function canImportModule(pythonBin, moduleName) {
  const probe = runCommand(
    pythonBin,
    ["-c", `import ${moduleName}`],
    { stdio: "ignore" },
  );
  return probe.status === 0;
}

function tryInstallPythonPackage(pythonBin) {
  const pipPackage = process.env.CONCLAVE_PIP_PACKAGE || "conclavereport";

  const direct = runCommand(pythonBin, ["-m", "pip", "install", "--upgrade", pipPackage]);
  if (direct.status === 0) {
    return true;
  }

  const userInstall = runCommand(pythonBin, ["-m", "pip", "install", "--user", "--upgrade", pipPackage]);
  return userInstall.status === 0;
}

function launch(config) {
  const pythonBin = detectPython();
  if (!pythonBin) {
    console.error("ConclaveReport launcher: Python 3 was not found in PATH.");
    process.exit(1);
  }

  if (!canImportModule(pythonBin, config.moduleName)) {
    const autoInstall = process.env.CONCLAVE_NPM_AUTO_INSTALL === "1";
    if (autoInstall) {
      console.error("ConclaveReport launcher: Python package missing, attempting install...");
      const installed = tryInstallPythonPackage(pythonBin);
      if (!installed || !canImportModule(pythonBin, config.moduleName)) {
        console.error("ConclaveReport launcher: failed to install Python package.");
        console.error("Run one of:");
        console.error("  python3 -m venv .venv && . .venv/bin/activate && pip install conclavereport");
        console.error("  pipx install conclavereport");
        process.exit(1);
      }
    } else {
      console.error("ConclaveReport launcher: Python package 'conclavereport' is not installed.");
      console.error("Run one of:");
      console.error("  python3 -m venv .venv && . .venv/bin/activate && pip install conclavereport");
      console.error("  pipx install conclavereport");
      console.error("Or set CONCLAVE_NPM_AUTO_INSTALL=1 to let the launcher attempt pip install.");
      process.exit(1);
    }
  }

  const args = process.argv.slice(2);
  const launched = runCommand(pythonBin, ["-m", config.moduleName, ...args]);
  process.exit(launched.status === null ? 1 : launched.status);
}

module.exports = { launch };
