import { mkdirSync, writeFileSync } from "node:fs";
import path from "node:path";
import { slugify, substituteVars } from "@/lib/artifacts";
import { quartoRender } from "@/lib/quarto";

/**
 * POST { name, content } → render the artifact (Quarto qmd, python chunks
 * executed by Quarto) to a standalone HTML page served by Next.js.
 * Returns the URL to display in an iframe.
 */
export async function POST(req: Request) {
  try {
    const { name, content, vars } = (await req.json()) as {
      name?: string;
      content?: string;
      vars?: { name: string; value: string }[];
    };
    if (!name || typeof content !== "string") {
      return Response.json(
        { ok: false, error: "name and content are required" },
        { status: 400 },
      );
    }

    const slug = slugify(name);
    const outDir = path.join(process.cwd(), "public", "exec", slug, "render");
    mkdirSync(outDir, { recursive: true });

    // tiny Quarto project with freeze: unchanged chunks are not re-executed
    writeFileSync(
      path.join(outDir, "_quarto.yml"),
      'project:\n  type: default\nexecute:\n  freeze: auto\n',
      "utf8",
    );
    writeFileSync(path.join(outDir, "doc.qmd"), substituteVars(content, vars), "utf8");

    const proc = await quartoRender(outDir, "html");

    if (proc.code !== 0) {
      return Response.json({
        ok: false,
        error: `quarto render failed (exit ${proc.code}): ${proc.out.slice(-800)}`,
      });
    }

    return Response.json({
      ok: true,
      url: `/exec/${slug}/render/doc.html`,
    });
  } catch (e) {
    console.error("[api/artifacts/render] POST failed:", e);
    return Response.json({ ok: false, error: String(e) }, { status: 500 });
  }
}
