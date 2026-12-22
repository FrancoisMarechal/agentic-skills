import { generateText } from "ai";
import { mistral } from "@ai-sdk/mistral";
import {
  appendJournalEntry,
  appendTodo,
  createIncludePending,
  ensureProjectOrg,
} from "@/lib/org";

/**
 * POST { action, project, ... }
 * - "ensure"  : create the project org file (+ optional integration pending file)
 * - "summary" : summarize a conversation and append it to the project journal
 * - "entry"   : append a given text as a journal entry
 * - "todo"    : append a TODO under * Tasks
 * Powers the per-project org task management of skills-ui.
 */
export async function POST(req: Request) {
  try {
    const { action, project, topic, title, body, todo, messages } =
      (await req.json()) as {
        action?: string;
        project?: string;
        topic?: string;
        title?: string;
        body?: string;
        todo?: string;
        messages?: { role: string; content?: string }[];
      };

    if (!project || !action) {
      return Response.json({ ok: false, error: "action and project are required" }, { status: 400 });
    }

    if (action === "ensure") {
      const { path, created } = ensureProjectOrg(project, topic);
      return Response.json({ ok: true, path, created });
    }

    if (action === "integrate") {
      if (!topic) {
        return Response.json({ ok: false, error: "topic required for integrate" }, { status: 400 });
      }
      ensureProjectOrg(project, topic);
      const integrated = createIncludePending(project, topic);
      return Response.json({ ok: true, integrated });
    }

    if (action === "summary") {
      if (!messages || messages.length === 0) {
        return Response.json({ ok: false, error: "messages required for summary" }, { status: 400 });
      }
      // compact conversation for the prompt
      const transcript = messages
        .map((m) => `${m.role}: ${m.content ?? ""}`)
        .join("\n\n")
        .slice(0, 30_000);
      const result = await generateText({
        model: mistral("mistral-large-latest"),
        system:
          "Summarize a conversation between a user and an assistant for an Org-mode journal entry. " +
          "Output ONLY org bullets, one per stage that actually occurred: " +
          "- curiosity: / - construction: / - maturation: / - validation: / - dissemination: " +
          "(1-3 bullets each, compact, no invented facts). Then a final line " +
          "- next: with the natural next action.",
        prompt: `Project: ${project}\n\nConversation:\n${transcript}`,
      });
      const p = appendJournalEntry(
        project,
        title ?? "Conversation summary",
        result.text,
      );
      return Response.json({ ok: true, path: p, summary: result.text });
    }

    if (action === "entry") {
      if (!body) return Response.json({ ok: false, error: "body required" }, { status: 400 });
      const p = appendJournalEntry(project, title ?? "Journal entry", body);
      return Response.json({ ok: true, path: p });
    }

    if (action === "todo") {
      if (!todo) return Response.json({ ok: false, error: "todo required" }, { status: 400 });
      const p = appendTodo(project, todo);
      return Response.json({ ok: true, path: p });
    }

    return Response.json({ ok: false, error: `unknown action "${action}"` }, { status: 400 });
  } catch (e) {
    console.error("[api/org-journal] POST failed:", e);
    return Response.json({ ok: false, error: String(e) }, { status: 500 });
  }
}
