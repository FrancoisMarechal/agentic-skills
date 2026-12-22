import { readFileSync, existsSync } from "node:fs";
import path from "node:path";
import { ARTIFACTS_DIR, slugify, substituteVars } from "@/lib/artifacts";
import { publishBlogPost } from "@/lib/blog";

/**
 * POST { chatId, block, category, title?, description?, hashtags?, draft?, vars? }
 * → publishes the chosen conversation block as a blog post in my-website.
 * Powers the 📣 Disseminate button of the report page.
 */
export async function POST(req: Request) {
  try {
    const {
      chatId,
      block,
      category,
      title,
      description,
      hashtags,
      draft,
      vars,
    } = (await req.json()) as {
      chatId?: string;
      block?: string;
      category?: string;
      title?: string;
      description?: string;
      hashtags?: string[];
      draft?: boolean;
      vars?: { name: string; value: string }[];
    };

    if (!chatId || !block || !category) {
      return Response.json(
        { ok: false, error: "chatId, block and category are required" },
        { status: 400 },
      );
    }

    const filePath = path.join(ARTIFACTS_DIR, chatId, `${slugify(block)}.md`);
    if (!existsSync(filePath)) {
      return Response.json(
        { ok: false, error: `block "${block}" has no saved version` },
        { status: 404 },
      );
    }
    let content = readFileSync(filePath, "utf8");
    content = content.replace(/^---\r?\n[\s\S]*?\r?\n---\r?\n?/, ""); // strip frontmatter
    content = substituteVars(content, vars ?? []);

    const res = publishBlogPost({
      category,
      title: title ?? block,
      content,
      description,
      hashtags,
      draft,
    });
    if (!res.ok) return Response.json(res, { status: 400 });
    return Response.json(res);
  } catch (e) {
    console.error("[api/disseminate] POST failed:", e);
    return Response.json({ ok: false, error: String(e) }, { status: 500 });
  }
}
