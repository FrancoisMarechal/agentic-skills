import { generateText } from "ai";
import { mistral } from "@ai-sdk/mistral";

/**
 * POST { name, question, selection, context } → the LLM's answer.
 * Used by the canvas "Ask LLM" flow: the answer comes back into the
 * canvas (not the chat thread) so the user can accept or reject it as a
 * replacement for the selected text.
 */
export async function POST(req: Request) {
  try {
    const { name, question, selection, context } = (await req.json()) as {
      name?: string;
      question?: string;
      selection?: string;
      context?: string;
    };
    if (!question || !selection) {
      return Response.json(
        { ok: false, error: "question and selection are required" },
        { status: 400 },
      );
    }

    const result = await generateText({
      model: mistral("mistral-large-latest"),
      system:
        "You are a precise technical editor inside a Quarto report canvas. " +
        "The user selected a passage and asks a question. " +
        "If the question asks for a correction, reformulation, completion or improvement of the SELECTION, " +
        "answer with ONLY the replacement text: same language, same style, no preamble, no explanation, " +
        "no surrounding quotes or markdown fences unless the selection itself had them. " +
        "If the question is factual or asks for advice, answer concisely (that answer can be rejected to keep the original).",
      prompt:
        `File: ${name ?? "(canvas artifact)"}\n\n` +
        `Selected text:\n"""\n${selection}\n"""\n\n` +
        (context ? `Text after the selection (context):\n"""\n${context.slice(0, 2000)}\n"""\n\n` : "") +
        `Question: ${question}`,
    });

    return Response.json({ ok: true, answer: result.text });
  } catch (e) {
    console.error("[api/ask] POST failed:", e);
    return Response.json({ ok: false, error: String(e) }, { status: 500 });
  }
}
