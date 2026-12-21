import { spawn } from "node:child_process";
import { cpSync, existsSync, mkdirSync, readdirSync, writeFileSync } from "node:fs";
import path from "node:path";
import { ARTIFACTS_DIR } from "@/lib/artifacts";

/**
 * POST { chatId, repoPath, title, messages, meta, vars, blockOrder }
 * → writes the conversation (messages, meta, variables, artifacts) into
 *   <repoPath>/skills-ui/<chatId>/, commits and pushes.
 * Runs once per save for chats the user opted in to git.
 */
export async function POST(req: Request) {
  try {
    const { chatId, repoPath, title, messages, meta, vars, blockOrder } =
      (await req.json()) as {
        chatId?: string;
        repoPath?: string;
        title?: string;
        messages?: unknown;
        meta?: unknown;
        vars?: unknown;
        blockOrder?: unknown;
      };

    if (!chatId || !repoPath || !existsSync(repoPath)) {
      return Response.json(
        { ok: false, error: "chatId and an existing repoPath are required" },
        { status: 400 },
      );
    }

    const run = (args: string[]) =>
      new Promise<{ code: number | null; out: string }>((resolve) => {
        const p = spawn("git", args, { cwd: repoPath });
        let out = "";
        p.stdout.on("data", (d) => (out += d.toString()));
        p.stderr.on("data", (d) => (out += d.toString()));
        const t = setTimeout(() => {
          p.kill("SIGKILL");
          resolve({ code: null, out: out + "\n[git timed out after 60s]" });
        }, 60_000);
        p.on("error", (e) => {
          clearTimeout(t);
          resolve({ code: null, out: `git not found: ${e.message}` });
        });
        p.on("close", (code) => {
          clearTimeout(t);
          resolve({ code, out });
        });
      });

    // sanity check: repoPath must be a git work tree
    const check = await run(["rev-parse", "--is-inside-work-tree"]);
    if (check.code !== 0 || check.out.trim() !== "true") {
      return Response.json(
        { ok: false, error: `${repoPath} is not a git repository: ${check.out.slice(0, 200)}` },
        { status: 400 },
      );
    }

    // write the conversation data
    const chatDir = path.join(repoPath, "skills-ui", chatId);
    mkdirSync(chatDir, { recursive: true });
    writeFileSync(
      path.join(chatDir, "chat.json"),
      JSON.stringify({ title, meta, vars, blockOrder, updatedAt: new Date().toISOString() }, null, 2),
      "utf8",
    );
    writeFileSync(
      path.join(chatDir, "messages.json"),
      JSON.stringify(messages ?? [], null, 2),
      "utf8",
    );

    // copy the chat's saved artifacts (md blocks)
    const srcArtifacts = path.join(ARTIFACTS_DIR, chatId);
    if (existsSync(srcArtifacts)) {
      for (const f of readdirSync(srcArtifacts)) {
        if (f.endsWith(".md")) {
          const dest = path.join(chatDir, "artifacts");
          mkdirSync(dest, { recursive: true });
          cpSync(path.join(srcArtifacts, f), path.join(dest, f));
        }
      }
    }

    // commit
    const target = `skills-ui/${chatId}`;
    await run(["add", "-A", target]);
    const commit = await run([
      "-c",
      "user.name=skills-ui",
      "-c",
      "user.email=skills-ui@local",
      "commit",
      "-m",
      `chat: update ${title ?? chatId}`,
    ]);
    if (commit.code !== 0 && !/nothing to commit|no changes added/i.test(commit.out)) {
      return Response.json(
        { ok: false, error: `git commit failed: ${commit.out.slice(-500)}` },
        { status: 500 },
      );
    }
    const committed = commit.code === 0;

    // push (nothing-to-commit also means nothing new to push)
    let pushed = false;
    if (committed) {
      const push = await run(["push"]);
      if (push.code !== 0) {
        return Response.json(
          { ok: false, error: `git push failed: ${push.out.slice(-500)}` },
          { status: 500 },
        );
      }
      pushed = true;
    }

    return Response.json({ ok: true, committed, pushed });
  } catch (e) {
    console.error("[api/git/sync] POST failed:", e);
    return Response.json({ ok: false, error: String(e) }, { status: 500 });
  }
}
