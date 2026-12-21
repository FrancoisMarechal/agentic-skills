import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import path from "node:path";
import { slugify, readArtifact, substituteVars } from "@/lib/artifacts";
import { quartoRender } from "@/lib/quarto";

// EPFL Quarto starter (theme styles/epfl.scss + format conventions).
const EPFL_STARTER =
  process.env.EPFL_QUARTO_STARTER ??
  "/Users/marech/Desktop/MyPersonalPages/epfl-quarto-starter";

/**
 * POST { chatId, title, description, blocks: [name, ...] } → assemble the
 * chat's report (description section first, then one section per block),
 * render it with Quarto, and return the URL to display.
 */
export async function POST(req: Request) {
  try {
    const { chatId, title, author, description, blocks, vars } = (await req.json()) as {
      chatId?: string;
      title?: string;
      author?: string;
      description?: string;
      blocks?: string[];
      vars?: { name: string; value: string }[];
    };
    if (!chatId) {
      return Response.json({ ok: false, error: "chatId is required" }, { status: 400 });
    }

    const slug = `report-${slugify(chatId)}`;
    const outDir = path.join(process.cwd(), "public", "exec", slug);
    mkdirSync(outDir, { recursive: true });

    // make the render dir a tiny Quarto project, styled with the EPFL starter
    // theme when available, with freeze enabled (chunks are only re-executed
    // when their source changed).
    const epflScss = path.join(EPFL_STARTER, "styles", "epfl.scss");
    if (existsSync(epflScss)) {
      mkdirSync(path.join(outDir, "styles"), { recursive: true });
      writeFileSync(
        path.join(outDir, "styles", "epfl.scss"),
        readFileSync(epflScss, "utf8"),
        "utf8",
      );
      writeFileSync(
        path.join(outDir, "_quarto.yml"),
        `project:
  type: default
execute:
  freeze: auto
format:
  html:
    theme:
      light:
        - default
        - styles/epfl.scss
    fontsize: 0.95rem
    linestretch: 1.6
    code-fold: true
    code-overflow: wrap
    highlight-style: github
    toc: true
    toc-depth: 3
    number-sections: true
    smooth-scroll: true
    anchor-sections: true
    grid:
      sidebar-width: 280px
      body-width: 820px
      margin-width: 250px
  pdf:
    papersize: a4
    fontsize: 11pt
    linestretch: 1.3
    margin:
      x: 2.2cm
      y: 2.2cm
    colorlinks: true
    linkcolor: "#FF0000"
    urlcolor: "#FF0000"
    toccolor: "#0F172A"
    highlight-style: github
  docx:
    highlight-style: github
`,
        "utf8",
      );
    } else {
      writeFileSync(
        path.join(outDir, "_quarto.yml"),
        'project:\n  type: default\nexecute:\n  freeze: auto\n',
        "utf8",
      );
    }

    // strip each block's own YAML frontmatter before embedding it
    // (a block is itself a valid qmd, but a report can only have one frontmatter)
    const stripFrontmatter = (s: string) =>
      s.replace(/^---\r?\n[\s\S]*?\r?\n---\r?\n?/, "");

    // assemble the report: YAML header, description, then blocks.
    // echo: false hides the code chunks; the outputs (figures) remain.
    let qmd = `---\ntitle: "${(title ?? "Report").replace(/"/g, "'")}"`;
    if (author && author.trim()) {
      qmd += `\nauthor: "${author.trim().replace(/"/g, "'")}"`;
    }
    qmd += `\ntoc: true\nnumber-sections: true\nexecute:\n  echo: false\n  freeze: auto\n---\n\n`;
    qmd += `# Description\n\n${substituteVars((description ?? "").trim(), vars) || "*(no description yet)*"}\n\n`;
    for (const block of blocks ?? []) {
      const content = readArtifact(block, chatId);
      qmd += `# ${block}\n\n`;
      // edit link: opens the corresponding canvas block from the rendered report
      qmd += `\`\`\`{=html}\n<a href="#" style="font-size:0.8rem;color:#888;" onclick="window.parent.postMessage({type:'edit-block',name:'${block}'}, '*');return false;">✏️ Edit this block in the canvas</a>\n\`\`\`\n\n`;
      qmd += content
        ? substituteVars(stripFrontmatter(content), vars) + "\n\n"
        : `*(block "${block}" has no saved version yet — open it in the canvas and click Save)*\n\n`;
    }
    writeFileSync(path.join(outDir, "doc.qmd"), qmd, "utf8");

    const proc = await quartoRender(outDir, "html");
    if (proc.code !== 0) {
      return Response.json({
        ok: false,
        error: `quarto render failed (exit ${proc.code}): ${proc.out.slice(-2000)}`,
      });
    }

    // also produce the downloadable PDF and DOCX versions (frozen chunks
    // are reused, only the formats are rendered; serialized by the queue)
    await quartoRender(outDir, "pdf");
    await quartoRender(outDir, "docx");

    const pdf = existsSync(path.join(outDir, "doc.pdf"))
      ? `/exec/${slug}/doc.pdf`
      : null;
    const docx = existsSync(path.join(outDir, "doc.docx"))
      ? `/exec/${slug}/doc.docx`
      : null;

    return Response.json({
      ok: true,
      url: `/exec/${slug}/doc.html`,
      pdf,
      docx,
    });
  } catch (e) {
    console.error("[api/report] POST failed:", e);
    return Response.json({ ok: false, error: String(e) }, { status: 500 });
  }
}
