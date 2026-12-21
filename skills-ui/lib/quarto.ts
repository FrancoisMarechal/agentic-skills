import { spawn } from "node:child_process";
import path from "node:path";

// Quarto project caches use a Deno KV store; two concurrent renders on the
// same folder produce "database is locked" errors. All quarto invocations of
// this server are therefore serialized through one promise queue.

let queue: Promise<unknown> = Promise.resolve();

/** Spawn quarto render and resolve with { code, out }. */
export function quartoRender(
  outDir: string,
  to: string,
  timeoutMs = 120_000,
): Promise<{ code: number | null; out: string }> {
  const run = () =>
    new Promise<{ code: number | null; out: string }>((resolve) => {
      const p = spawn("quarto", ["render", "doc.qmd", "--to", to], {
        cwd: outDir,
      });
      let out = "";
      p.stdout.on("data", (d) => (out += d.toString()));
      p.stderr.on("data", (d) => (out += d.toString()));
      const t = setTimeout(() => {
        p.kill("SIGKILL");
        resolve({ code: null, out: out + `\n[quarto render --to ${to} timed out after ${timeoutMs / 1000}s]` });
      }, timeoutMs);
      p.on("error", (e) => {
        clearTimeout(t);
        resolve({ code: null, out: `quarto not found: ${e.message}` });
      });
      p.on("close", (code) => {
        clearTimeout(t);
        resolve({ code, out });
      });
    });

  const result = queue.then(run);
  // keep the queue usable even if a render throws
  queue = result.catch(() => undefined);
  return result;
}
