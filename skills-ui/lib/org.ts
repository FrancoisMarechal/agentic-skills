import { existsSync, mkdirSync, readFileSync, writeFileSync, appendFileSync } from "node:fs";
import path from "node:path";
import os from "node:os";
import { slugify } from "./artifacts";

/**
 * Per-project Org task management: one org file per skills-ui project,
 * living in the shared workspace repo next to the personal journal
 * (org/projects/<slug>.org), integrated into reasoning-v1.org through the
 * journal-pending include mechanism (merged by sync-workspace.sh).
 */

export function orgRoot(): string {
  return process.env.ORG_ROOT ?? path.join(os.homedir(), "GitWorkspace/workspace/org");
}

export function projectOrgPath(projectName: string): string {
  return path.join(orgRoot(), "projects", `${slugify(projectName)}.org`);
}

/** Create the project org file if missing. */
export function ensureProjectOrg(
  projectName: string,
  topic?: string,
): { path: string; created: boolean } {
  const p = projectOrgPath(projectName);
  mkdirSync(path.dirname(p), { recursive: true });
  if (existsSync(p)) return { path: p, created: false };
  const header = [
    `#+TITLE: Project ${projectName}`,
    "#+AUTHOR: Francois Marechal",
    `#+FILETAGS: :project:${slugify(projectName)}:agir:${topic ? `topic${topic}:` : ""}`,
    "#+STARTUP: overview",
    "#+TODO: TODO(t) NEXT(n) | DONE(d) CANCELLED(c)",
    "",
    "Task management and agent-action journal for this project.",
    "Auto-maintained by skills-ui; integrated into reasoning-v1.org by include.",
    "",
    "* Tasks",
    "",
    "* Journal",
    "",
  ].join("\n");
  writeFileSync(p, header, "utf8");
  return { path: p, created: true };
}

/** Append a journal entry (agent action log or conversation summary). */
export function appendJournalEntry(projectName: string, title: string, body: string): string {
  const p = ensureProjectOrg(projectName).path;
  const now = new Date();
  const stamp = now.toISOString().slice(0, 10);
  const time = now.toISOString().slice(11, 16);
  appendFileSync(
    p,
    `** [${stamp} ${time}] ${title}\n${body.trim()}\n\n`,
    "utf8",
  );
  return p;
}

/** Append a TODO item under * Tasks. */
export function appendTodo(projectName: string, todo: string): string {
  const p = ensureProjectOrg(projectName).path;
  let content = readFileSync(p, "utf8");
  // insert right after the "* Tasks" heading (first occurrence)
  content = content.replace(/^(\* Tasks\n)/m, `$1- TODO ${todo.trim()}\n`);
  writeFileSync(p, content, "utf8");
  return p;
}

/**
 * Integrate the project org file into the personal journal via the
 * pending-file mechanism: sync-workspace.sh merges the entry (containing an
 * org #+INCLUDE with the project's keywords) under topic NN / month YYYY-MM.
 */
export function createIncludePending(
  projectName: string,
  topic: string, // two-digit topic number, e.g. "04"
): string {
  const pendingDir = path.join(orgRoot(), "journal-pending");
  mkdirSync(pendingDir, { recursive: true });
  const date = new Date();
  const day = date.toISOString().slice(0, 10);
  const month = date.toISOString().slice(0, 7);
  const slug = slugify(projectName);
  const p = path.join(pendingDir, `${day}-${slug}-include.org`);
  writeFileSync(
    p,
    [
      `# TOPIC: ${topic}`,
      `# DATE: ${month}`,
      "",
      `*** [${day}] Project ${projectName}: org task management opened (skills-ui)`,
      ":PROPERTIES:",
      ":ENTRY_TYPE: journal",
      ":LEVELS:    construction",
      ":END:",
      `- construction: opened the project org file (tasks + agent-action journal), maintained from skills-ui conversations`,
      `#+INCLUDE: "projects/${slug}.org" :minlevel 3 :lines "5-"`,
      "",
    ].join("\n"),
    "utf8",
  );
  return p;
}
