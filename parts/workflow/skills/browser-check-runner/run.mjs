#!/usr/bin/env node
// Runs one headless Playwright check and prints one JSON report on stdout.
// Exit 0: a report (page-step failures are inside it). Exit 2: a runner-side
// failure, the reason on stderr. Exit 130/143: stopped by SIGINT/SIGTERM.
import { spawn, execFileSync } from "node:child_process";
import { createRequire } from "node:module";
import { pathToFileURL } from "node:url";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { parseArgs } from "node:util";

const PLAYWRIGHT_VERSION = "1.60.0";
const DEFAULT_TIMEOUT_SECONDS = 120;

const MAX_TIMEOUT_SECONDS = (2 ** 31 - 1) / 1000; // setTimeout's largest delay, in seconds
const TITLE_DEADLINE_SECONDS = 5;

class RunnerError extends Error {
  constructor(message, options) {
    super(message, options);
    this.name = "RunnerError";
  }
}

let browser = null;
let launching = null;
let npmChild = null;
let installDirectory = null;
let report = null;
// Where a fault outside any promise chain goes: setup → shutdown(2), steps → stepsError,
// after-steps → notes, reported → stderr (the report is already on stdout).
/** @type {"setup" | "steps" | "after-steps" | "reported"} */
let phase = "setup";
let shuttingDown = null;
const STOP_WAIT_SECONDS = 5;

function parseArguments(argv) {
  let values;
  try {
    ({ values } = parseArgs({
      args: argv,
      options: {
        url: { type: "string" },
        viewport: { type: "string", default: "1280x800" },
        steps: { type: "string" },
        shots: { type: "string" },
        timeout: { type: "string", default: String(DEFAULT_TIMEOUT_SECONDS) },
      },
      strict: true,
      allowPositionals: false,
    }));
  } catch (error) {
    throw new RunnerError(error.message, { cause: error });
  }
  if (!values.url) throw new RunnerError("--url is required");
  const match = /^(\d+)x(\d+)$/.exec(values.viewport);
  if (!match) throw new RunnerError(`--viewport must look like 1280x800, got ${values.viewport}`);
  const timeoutSeconds = Number(values.timeout);
  if (!Number.isFinite(timeoutSeconds) || timeoutSeconds <= 0 || timeoutSeconds > MAX_TIMEOUT_SECONDS) {
    throw new RunnerError(`--timeout must be a number of seconds above 0 and at most ${MAX_TIMEOUT_SECONDS}`);
  }
  return {
    url: values.url,
    viewport: values.viewport,
    viewportSize: { width: Number(match[1]), height: Number(match[2]) },
    steps: values.steps ?? null,
    shots: values.shots ?? null,
    timeoutSeconds,
  };
}

function cacheDirectory() {
  const cacheRoot = process.env.XDG_CACHE_HOME || path.join(os.homedir(), ".cache");
  return path.join(cacheRoot, "browser-check", `playwright-${PLAYWRIGHT_VERSION}`);
}

function installedVersion(directory) {
  try {
    return JSON.parse(fs.readFileSync(path.join(directory, "node_modules", "playwright", "package.json"), "utf8")).version;
  } catch {
    return null; // not installed or unreadable: treated as absent
  }
}

function runChild(command, args) {
  return new Promise((resolve, reject) => {
    // npm and the browser installer write only to stderr: stdout is the report.
    const child = spawn(command, args, { stdio: ["ignore", 2, 2] });
    npmChild = child;
    child.on("error", (error) => reject(new RunnerError(`${command} could not start: ${error.message}`, { cause: error })));
    child.on("close", (code, signal) => {
      npmChild = null;
      if (code === 0) resolve();
      else reject(new RunnerError(`${command} ${args[0] ?? ""} failed (${signal ?? `exit ${code}`})`));
    });
  });
}

// A crash between the two renames below leaves a `.stale-<pid>` aside. An aside is never read,
// only removed, so any run may remove any of them, another run's included.
function sweepStaleAsides(parent) {
  let names;
  try {
    names = fs.readdirSync(parent);
  } catch {
    return; // nothing to sweep is not a reason to stop an install
  }
  for (const name of names) {
    if (!name.startsWith("playwright-") || !name.includes(".stale-")) continue;
    try {
      fs.rmSync(path.join(parent, name), { recursive: true, force: true });
    } catch {
      // another run may be removing the same aside
    }
  }
}

async function installPlaywright(target) {
  const parent = path.dirname(target);
  fs.mkdirSync(parent, { recursive: true });
  sweepStaleAsides(parent);
  const temporary = fs.mkdtempSync(path.join(parent, `playwright-${PLAYWRIGHT_VERSION}.tmp-`));
  installDirectory = temporary;
  try {
    await runChild("npm", [
      "install", `playwright@${PLAYWRIGHT_VERSION}`, "--prefix", temporary,
      "--no-save", "--ignore-scripts", "--no-fund", "--no-audit", "--loglevel=error",
    ]);
    if (installedVersion(temporary) !== PLAYWRIGHT_VERSION) {
      throw new RunnerError(`npm did not install playwright@${PLAYWRIGHT_VERSION}`);
    }
    try {
      fs.renameSync(temporary, target);
    } catch (firstError) {
      // The target exists. Another run may have installed the right version meanwhile: keep it.
      // Otherwise the stale target is renamed aside in one atomic step (never read, then deleted),
      // the new install is renamed into place, and the aside copy is removed afterwards.
      if (installedVersion(target) === PLAYWRIGHT_VERSION) return;
      const aside = `${target}.stale-${process.pid}`;
      try {
        fs.renameSync(target, aside);
      } catch (asideError) {
        if (installedVersion(target) === PLAYWRIGHT_VERSION) return;
        throw new RunnerError(`could not move the stale install aside: ${firstError.message}; ${asideError.message}`, { cause: asideError });
      }
      try {
        fs.renameSync(temporary, target);
      } catch (secondError) {
        if (installedVersion(target) === PLAYWRIGHT_VERSION) return;
        throw new RunnerError(`could not move the install into place: ${firstError.message}; ${secondError.message}`, { cause: secondError });
      } finally {
        fs.rmSync(aside, { recursive: true, force: true });
      }
    }
  } finally {
    fs.rmSync(temporary, { recursive: true, force: true });
    installDirectory = null;
  }
}

async function loadPlaywright(notes) {
  const target = cacheDirectory();
  if (installedVersion(target) !== PLAYWRIGHT_VERSION) {
    const started = Date.now();
    await installPlaywright(target);
    notes.push(`Playwright installed in ${Math.round((Date.now() - started) / 1000)} s`);
  }
  const require = createRequire(path.join(target, "package.json"));
  try {
    return { playwright: require("playwright"), target };
  } catch (error) {
    throw new RunnerError(`cannot import playwright from ${target}: ${error.message}`, { cause: error });
  }
}

async function launchBrowser({ playwright, target }, notes) {
  const launchOptions = { headless: true, handleSIGINT: false, handleSIGTERM: false, handleSIGHUP: false };
  try {
    return await playwright.chromium.launch(launchOptions);
  } catch (error) {
    if (!/Executable doesn't exist/i.test(String(error.message))) {
      throw new RunnerError(`cannot launch the browser: ${error.message}`, { cause: error });
    }
  }
  const started = Date.now();
  await runChild(process.execPath, [path.join(target, "node_modules", "playwright", "cli.js"), "install", "chromium-headless-shell"]);
  notes.push(`browser downloaded in ${Math.round((Date.now() - started) / 1000)} s`);
  try {
    return await playwright.chromium.launch(launchOptions);
  } catch (error) {
    throw new RunnerError(`cannot launch the browser: ${error.message}`, { cause: error });
  }
}

function shotsDirectory(option) {
  if (option) return path.resolve(option);
  let sha;
  try {
    sha = execFileSync("git", ["rev-parse", "--short", "HEAD"], { encoding: "utf8", stdio: ["ignore", "pipe", "ignore"] }).trim();
  } catch (error) {
    throw new RunnerError("--shots is required outside a git repository", { cause: error }); // git failed: no sha to file under
  }
  return path.join(os.homedir(), ".claude", "greenbelay", "attestations", sha);
}

function describe(error) {
  return String(error && error.stack ? error.stack : error);
}

function withDeadline(pending, seconds) {
  let timer;
  const deadline = new Promise((_, reject) => {
    timer = setTimeout(() => reject(new Error(`timed out after ${seconds} s`)), seconds * 1000);
  });
  pending.catch(() => {}); // a step still running after the deadline is torn down with the browser; its late error is not news
  return Promise.race([pending, deadline]).finally(() => clearTimeout(timer));
}

async function check(options, notes) {
  const loaded = await loadPlaywright(notes);
  launching = launchBrowser(loaded, notes);
  browser = await launching;
  report = {
    url: options.url,
    viewport: options.viewport,
    title: null,
    result: null,
    navigationError: null,
    stepsError: null,
    console: [],
    pageErrors: [],
    failedRequests: [],
    httpErrors: [],
    shots: [],
    notes,
  };
  const context = await browser.newContext({ viewport: options.viewportSize });
  const page = await context.newPage();
  page.on("console", (message) => report.console.push({ type: message.type(), text: message.text() }));
  page.on("pageerror", (error) => report.pageErrors.push(String(error && error.stack ? error.stack : error)));
  page.on("requestfailed", (request) =>
    report.failedRequests.push({ method: request.method(), url: request.url(), failure: request.failure()?.errorText ?? "" }));
  page.on("response", (response) => {
    if (response.status() >= 400) {
      report.httpErrors.push({ method: response.request().method(), url: response.url(), status: response.status() });
    }
  });

  let directory = null;
  const requestedShots = [];
  const shot = (name) => {
    directory ??= shotsDirectory(options.shots);
    fs.mkdirSync(directory, { recursive: true });
    const file = path.join(directory, name);
    requestedShots.push(file);
    return file;
  };

  const run = async () => {
    try {
      await page.goto(options.url, { waitUntil: "load" });
      await page.waitForLoadState("networkidle", { timeout: 5000 }).catch(() => {}); // a page that never idles is still reported as loaded
    } catch (error) {
      report.navigationError = String(error.message);
      return;
    }
    if (options.steps) {
      const steps = await import(pathToFileURL(path.resolve(options.steps)).href);
      report.result = (await steps.default(page, { shot })) ?? null;
    }
  };
  phase = "steps";
  try {
    await withDeadline(run(), options.timeoutSeconds);
  } catch (error) {
    report.stepsError = describe(error);
  } finally {
    phase = "after-steps";
  }
  report.url = page.url();
  try {
    report.title = await withDeadline(page.title(), TITLE_DEADLINE_SECONDS);
  } catch {
    report.title = null; // the page may be gone or hung after a failed step
  }
  for (const file of requestedShots) {
    if (fs.existsSync(file)) report.shots.push(file);
    else notes.push(`shot not written: ${file}`);
  }
  return report;
}

// Resolves with what `pending` gives, or with `fallback` after STOP_WAIT_SECONDS.
function withinStopWait(pending, fallback = undefined) {
  const timedOut = new Promise((resolve) => setTimeout(() => resolve(fallback), STOP_WAIT_SECONDS * 1000).unref());
  return Promise.race([pending, timedOut]);
}

// The one way out of a run that has not printed its report: a signal, or a fault before the report.
// It stops npm, removes the unfinished install, closes the browser (a pending launch included),
// each wait bounded, then exits. A second call returns the first one's promise.
function shutdown(reason, code) {
  shuttingDown ??= stopEverything(reason, code);
  return shuttingDown;
}

async function stopEverything(reason, code) {
  process.exitCode = code; // kept even if the loop drains during a wait, before process.exit below
  process.stderr.write(`${reason}: closing the browser\n`);
  const child = npmChild;
  if (child) {
    // the temp install is removed only after npm has stopped writing into it, or after a bounded wait
    const closed = new Promise((resolve) => child.once("close", resolve));
    child.kill("SIGTERM");
    await withinStopWait(closed);
  }
  if (installDirectory) {
    try {
      fs.rmSync(installDirectory, { recursive: true, force: true });
    } catch (error) {
      process.stderr.write(`could not remove ${installDirectory}: ${error.message}\n`);
    }
  }
  try {
    // a launch still pending is waited for, so its browser is closed too; main's own
    // closeBrowser may close the same browser as the faulted flow unwinds, which is harmless
    const pendingBrowser = browser ?? (launching
      ? await withinStopWait(launching.catch((error) => {
        process.stderr.write(`launch failed during stop: ${error.message}\n`);
        return null;
      }), null)
      : null);
    if (pendingBrowser) await withinStopWait(pendingBrowser.close());
  } catch (error) {
    process.stderr.write(`close failed: ${error.message}\n`);
  }
  process.exit(code);
}

async function closeBrowser() {
  if (!browser) return;
  try {
    await browser.close();
  } catch (error) {
    process.stderr.write(`close failed: ${error.message}\n`);
  }
}

// A fault outside any promise chain, routed by `phase`.
function onFault(error) {
  if (shuttingDown) {
    process.stderr.write(`browser-check-runner: fault during shutdown: ${describe(error)}\n`);
  } else if (phase === "steps") {
    report.stepsError ??= describe(error);
  } else if (phase === "after-steps") {
    report.notes.push(`unhandled error after the steps: ${describe(error)}`);
  } else if (phase === "reported") {
    process.stderr.write(`browser-check-runner: fault after the report: ${describe(error)}\n`);
  } else {
    process.stderr.write(`browser-check-runner: ${describe(error)}\n`);
    void shutdown("fault", 2);
  }
}

async function main() {
  const options = parseArguments(process.argv.slice(2));
  // stdout carries only the report: a steps module's console output goes to stderr
  console.log = console.info = console.debug = console.error;
  process.on("SIGINT", () => void shutdown("SIGINT", 130));
  process.on("SIGTERM", () => void shutdown("SIGTERM", 143));
  process.on("unhandledRejection", onFault);
  process.on("uncaughtException", onFault);
  const notes = [];
  try {
    await check(options, notes);
  } finally {
    await closeBrowser();
  }
  let serialised;
  try {
    serialised = JSON.stringify(report);
  } catch (error) {
    report.result = null;
    report.stepsError = `result is not JSON-serialisable: ${error.message}`;
    serialised = JSON.stringify(report);
  }
  if (shuttingDown) return; // a run that finished during a shutdown's wait prints no report
  process.stdout.write(`${serialised}\n`);
  phase = "reported"; // no fault callback can run between the write call and this line
}

main().catch((error) => {
  if (shuttingDown) return; // the shutdown owns the exit and has said why
  process.stderr.write(`browser-check-runner: ${error && error.message ? error.message : error}\n`);
  process.exitCode = 2;
});
