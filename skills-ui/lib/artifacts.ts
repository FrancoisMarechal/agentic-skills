import { existsSync, mkdirSync, readFileSync, readdirSync, renameSync, statSync, writeFileSync } from "node:fs";
import path from "node:path";

// Artifacts live in skills-ui/artifacts/<chatId>/ (versionable with git).
export const ARTIFACTS_DIR = path.join(process.cwd(), "artifacts");
const VERSIONS_DIR = path.join(ARTIFACTS_DIR, ".versions");

export function slugify(name: string): string {
  return (
    name
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, "-")
      .replace(/^-+|-+$/g, "")
      .slice(0, 64) || "artifact"
  );
}

function chatDir(chatId: string): string {
  return path.join(ARTIFACTS_DIR, chatId || "default");
}

/**
 * Save an artifact to artifacts/<chatId>/<slug>.md. If the file already
 * exists, the previous version is moved to artifacts/.versions/.
 */
export function saveArtifact(
  name: string,
  content: string,
  chatId = "default",
): { ok: boolean; slug: string; path: string; error?: string } {
  try {
    const dir = chatDir(chatId);
    mkdirSync(dir, { recursive: true });
    const slug = slugify(name);
    const filePath = path.join(dir, `${slug}.md`);

    if (existsSync(filePath)) {
      mkdirSync(VERSIONS_DIR, { recursive: true });
      const stamp = new Date().toISOString().replace(/[:.]/g, "-");
      renameSync(filePath, path.join(VERSIONS_DIR, `${chatId}-${slug}-${stamp}.md`));
    }
    writeFileSync(filePath, content, "utf8");
    return { ok: true, slug, path: `artifacts/${chatId}/${slug}.md` };
  } catch (e) {
    return { ok: false, slug: slugify(name), path: "", error: String(e) };
  }
}

/** Read the saved content of an artifact of a chat, or null if not found. */
export function readArtifact(name: string, chatId = "default"): string | null {
  const filePath = path.join(chatDir(chatId), `${slugify(name)}.md`);
  if (!existsSync(filePath)) return null;
  return readFileSync(filePath, "utf8");
}

/** List the saved artifact names of a chat. */
export function listArtifacts(chatId = "default"): { name: string; bytes: number }[] {
  const dir = chatDir(chatId);
  if (!existsSync(dir)) return [];
  return readdirSync(dir)
    .filter((f) => f.endsWith(".md"))
    .map((f) => ({
      name: f.replace(/\.md$/, ""),
      bytes: statSync(path.join(dir, f)).size,
    }));
}

/**
 * Replace {{name}} placeholders with the chat's variable values.
 * vars: array of { name, value } (value is raw text, e.g. "12.5" or "ammoniac").
 */
export function substituteVars(
  content: string,
  vars: { name: string; value: string }[] | undefined,
): string {
  if (!vars || vars.length === 0) return content;
  let out = content;
  for (const v of vars) {
    if (!v.name) continue;
    const re = new RegExp(`\\{\\{\\s*${v.name.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}\\s*\\}\\}`, "g");
    out = out.replace(re, v.value);
  }
  return out;
}
