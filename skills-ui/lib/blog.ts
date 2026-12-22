import { existsSync, mkdirSync, writeFileSync } from "node:fs";
import path from "node:path";
import os from "node:os";

/**
 * Publish a blog post into the user's Quarto blog (my-website).
 * Convention: blog/<NN.category>/<DD.MM.YYYY><Name>/index.qmd with the
 * site's frontmatter format (title, author, date, description, categories,
 * hashtags, draft, sharing).
 */

const CATEGORY_FOLDERS: Record<string, string> = {
  energy: "01.energy",
  opinions: "02.opinions",
  system: "03.system",
};

export function blogRoot(): string {
  return process.env.BLOG_PATH ?? path.join(os.homedir(), "Desktop/MyPersonalPages/my-website");
}

export function slugify(s: string): string {
  return s
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/(^-|-$)/g, "");
}

export function publishBlogPost(input: {
  category: string;
  title: string;
  content: string;
  description?: string;
  hashtags?: string[];
  draft?: boolean;
  date?: string; // ISO yyyy-mm-dd
  author?: string;
}): { ok: boolean; path?: string; error?: string } {
  const root = blogRoot();
  const catFolder = CATEGORY_FOLDERS[input.category.toLowerCase()];
  if (!catFolder) {
    return { ok: false, error: `unknown category "${input.category}" (energy | opinions | system)` };
  }
  if (!existsSync(path.join(root, "blog"))) {
    return { ok: false, error: `${root} has no blog/ folder — is this the my-website repo?` };
  }
  const date = input.date ?? new Date().toISOString().slice(0, 10);
  const [y, m, d] = date.split("-");
  const name = input.title.replace(/[^a-zA-Z0-9]+/g, "");
  const dirName = `${d}.${m}.${y}${name}`;
  const dir = path.join(root, "blog", catFolder, dirName);
  mkdirSync(dir, { recursive: true });
  const fm = [
    "---",
    `title: "${input.title.replace(/"/g, "'")}"`,
    `author: "${input.author ?? "Francois Marechal"}"`,
    `date: "${date}"`,
    `description: "${(input.description ?? input.title).replace(/"/g, "'")}"`,
    `categories: [${input.category.toLowerCase()}]`,
    `hashtags: [${(input.hashtags ?? []).map((h) => `"${h}"`).join(", ")}]`,
    `draft: ${input.draft ?? true}`,
    "sharing:",
    "  bluesky: true",
    "  linkedin: true",
    "format:",
    "  html:",
    "    toc: true",
    "---",
    "",
  ].join("\n");
  writeFileSync(path.join(dir, "index.qmd"), fm + input.content.trim() + "\n", "utf8");
  return { ok: true, path: dir };
}
