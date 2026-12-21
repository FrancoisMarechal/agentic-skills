import { spawn } from "node:child_process";
import { mkdirSync, writeFileSync } from "node:fs";
import path from "node:path";
import { slugify, substituteVars } from "@/lib/artifacts";

/**
 * POST { name, content } → execute the ```{python} chunks of an artifact
 * (Quarto-style) server-side with matplotlib (Agg), save figures as PNG to
 * public/exec/<slug>/, and return per-chunk stdout / errors / figure URLs.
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

    // extract Quarto-style python chunks
    const chunkRe = /```{python}\r?\n([\s\S]*?)```/g;
    const chunks = [...substituteVars(content, vars).matchAll(chunkRe)].map((m) => m[1]);
    if (chunks.length === 0) {
      return Response.json(
        { ok: false, error: "No ```{python} chunks found in the artifact." },
        { status: 400 },
      );
    }

    const slug = slugify(name);
    const outDir = path.join(process.cwd(), "public", "exec", slug);
    mkdirSync(outDir, { recursive: true });

    // write each chunk to its own file (avoids quoting issues)
    chunks.forEach((code, i) => {
      writeFileSync(path.join(outDir, `chunk-${i}.py`), code, "utf8");
    });

    // runner: executes chunks sequentially in one namespace, captures stdout,
    // saves newly created matplotlib figures after each chunk.
    const runner = `
import io, contextlib, json, os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUTDIR = os.path.dirname(os.path.abspath(__file__))
results = []
G = {"plt": plt, "__name__": "__main__"}

for i in range(${chunks.length}):
    with open(os.path.join(OUTDIR, f"chunk-{i}.py"), "r") as f:
        code = f.read()
    before = set(plt.get_fignums())
    buf = io.StringIO()
    error = None
    try:
        with contextlib.redirect_stdout(buf):
            exec(compile(code, f"chunk-{i}.py", "exec"), G)
    except Exception as e:
        error = f"{type(e).__name__}: {e}"
    figures = []
    for num in plt.get_fignums():
        if num not in before:
            p = os.path.join(OUTDIR, f"fig-{i}-{len(figures)}.png")
            try:
                plt.figure(num).savefig(p, dpi=120, bbox_inches="tight")
                figures.append(f"/exec/${slug}/fig-{i}-{len(figures) - 1}.png")
            except Exception as e:
                error = error or f"savefig failed: {e}"
    results.append({
        "stdout": buf.getvalue(),
        "error": error,
        "figures": figures,
    })

print("<<<EXEC>>>" + json.dumps(results) + "<<<END>>>")
`;
    writeFileSync(path.join(outDir, "runner.py"), runner, "utf8");

    const proc = await new Promise<{ code: number | null; out: string }>(
      (resolve) => {
        const p = spawn("python3", ["runner.py"], {
          cwd: outDir,
          env: { ...process.env, MPLBACKEND: "Agg" },
        });
        let out = "";
        p.stdout.on("data", (d) => (out += d.toString()));
        p.stderr.on("data", (d) => (out += d.toString()));
        const t = setTimeout(() => {
          p.kill("SIGKILL");
          resolve({ code: null, out: out + "\n[execution timed out after 60s]" });
        }, 60_000);
        p.on("close", (code) => {
          clearTimeout(t);
          resolve({ code, out });
        });
      },
    );

    const m = proc.out.match(/<<<EXEC>>>([\s\S]*?)<<<END>>>/);
    if (!m) {
      return Response.json({
        ok: false,
        error: `Execution failed (exit ${proc.code}): ${proc.out.slice(-500)}`,
      });
    }
    const results = JSON.parse(m[1]) as {
      stdout: string;
      error: string | null;
      figures: string[];
    }[];
    return Response.json({ ok: true, chunks: results });
  } catch (e) {
    console.error("[api/artifacts/execute] POST failed:", e);
    return Response.json({ ok: false, error: String(e) }, { status: 500 });
  }
}
