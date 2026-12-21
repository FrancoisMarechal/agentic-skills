import { saveArtifact, readArtifact, listArtifacts } from "@/lib/artifacts";

/** POST { name, content, chatId } → saves artifacts/<chatId>/<slug>.md with version history. */
export async function POST(req: Request) {
  try {
    const { name, content, chatId } = (await req.json()) as {
      name?: string;
      content?: string;
      chatId?: string;
    };
    if (!name || typeof content !== "string") {
      return Response.json(
        { ok: false, error: "name and content are required" },
        { status: 400 },
      );
    }
    const result = saveArtifact(name, content, chatId);
    if (!result.ok) {
      return Response.json({ ok: false, error: result.error }, { status: 500 });
    }
    return Response.json({
      ok: true,
      id: result.slug,
      name: result.slug,
      path: result.path,
    });
  } catch (e) {
    console.error("[api/artifacts] POST failed:", e);
    return Response.json({ ok: false, error: String(e) }, { status: 500 });
  }
}

/** GET ?chatId=X → list artifacts of a chat; ?chatId=X&name=N → read its content. */
export async function GET(req: Request) {
  try {
    const url = new URL(req.url);
    const chatId = url.searchParams.get("chatId") ?? "default";
    const name = url.searchParams.get("name");
    if (name) {
      const content = readArtifact(name, chatId);
      if (content === null) {
        return Response.json({ ok: false, error: "not found" }, { status: 404 });
      }
      return Response.json({ ok: true, name, content });
    }
    return Response.json({ ok: true, artifacts: listArtifacts(chatId) });
  } catch {
    return Response.json({ ok: true, artifacts: [] });
  }
}
