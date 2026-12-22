"use client";

import { useCallback, useEffect, useState } from "react";
import { useStore } from "./Store";
import { useCanvas } from "./Canvas";

/**
 * Quarto report of a chat: title (editable, deduced from the chat's first
 * prompt), a description section (first block), then the chat's canvas
 * artifacts as report blocks that can be moved relative to each other.
 * The report is compiled automatically on open; an Edit button switches to
 * the block editor.
 */
export function ReportPage({
  chatId,
  onBack,
}: {
  chatId: string;
  onBack: () => void;
}) {
  const { store, moveBlock, removeBlock, addBlock, setReportMeta, updateTitle, setChatVar, removeChatVar, toggleBlockHidden } = useStore();
  const { open } = useCanvas();
  const chat = store.chats.find((c) => c.id === chatId);
  const blocks = store.blockOrder[chatId] ?? [];
  const hidden = store.hiddenBlocks?.[chatId] ?? [];
  const visibleBlocks = blocks.filter((b) => !hidden.includes(b));
  const meta = store.reportMeta?.[chatId] ?? {
    title: chat?.title ?? "Report",
    author: "",
    description: "",
  };

  const vars = store.chatVars?.[chatId] ?? [];
  const [mode, setMode] = useState<"view" | "edit">("view");
  const [available, setAvailable] = useState<string[]>([]);
  const [rendering, setRendering] = useState(false);
  const [renderUrl, setRenderUrl] = useState<string | null>(null);
  const [pdfUrl, setPdfUrl] = useState<string | null>(null);
  const [docxUrl, setDocxUrl] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const render = useCallback(async () => {
    setRendering(true);
    setError(null);
    try {
      const res = await fetch("/api/report", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({
          chatId,
          title: meta.title,
          author: meta.author,
          description: meta.description,
          blocks: visibleBlocks,
          vars,
        }),
      });
      const data = (await res.json()) as {
        ok?: boolean;
        url?: string;
        pdf?: string;
        docx?: string;
        error?: string;
      };
      if (!data.ok || !data.url) throw new Error(data.error ?? "render failed");
      setRenderUrl(data.url + "?t=" + Date.now());
      setPdfUrl(data.pdf ?? null);
      setDocxUrl(data.docx ?? null);
    } catch (e) {
      setError(String(e));
    } finally {
      setRendering(false);
    }
  }, [chatId, meta.title, meta.author, meta.description, visibleBlocks, vars]);

  // edit links inside the rendered report: clicking "✏️ Edit this block in
  // the canvas" in the iframe opens the block for correction
  useEffect(() => {
    const onMessage = async (e: MessageEvent) => {
      const data = e.data as { type?: string; name?: string };
      if (data?.type !== "edit-block" || !data.name) return;
      let content = "";
      try {
        const res = await fetch(
          `/api/artifacts?chatId=${encodeURIComponent(chatId)}&name=${encodeURIComponent(data.name)}`,
        );
        const d = (await res.json()) as { content?: string };
        content = d.content ?? "";
      } catch {
        // start from empty if not found
      }
      onBack(); // switch back to the chat view
      await open(
        { id: data.name, name: data.name, content },
        { skipRender: true },
      );
    };
    window.addEventListener("message", onMessage);
    return () => window.removeEventListener("message", onMessage);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [chatId]);

  // the report is always compiled automatically: on open, and again
  // whenever the title, description, variables or block list change
  // (no need to press the render button)
  useEffect(() => {
    const t = setTimeout(() => {
      render();
    }, 2500);
    return () => clearTimeout(t);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [chatId, meta.title, meta.author, meta.description, visibleBlocks, vars, mode]);

  // artifacts saved for this chat but not yet in the report
  useEffect(() => {
    fetch(`/api/artifacts?chatId=${encodeURIComponent(chatId)}`)
      .then((r) => r.json())
      .then((d: { artifacts?: { name: string }[] }) =>
        setAvailable((d.artifacts ?? []).map((a) => a.name)),
      )
      .catch(() => setAvailable([]));
  }, [chatId, mode]);

  const addable = available.filter((a) => !blocks.includes(a));

  return (
    <div className="flex min-w-0 flex-1 flex-col">
      <header className="flex flex-wrap items-center gap-2 border-b px-6 py-3">
        <input
          value={chat?.title ?? ""}
          onChange={(e) => updateTitle(chatId, e.target.value)}
          className="w-40 rounded-lg px-2 py-1 text-xs text-neutral-500 outline-none hover:bg-neutral-50 focus:bg-neutral-50"
          title="Chat name (editable)"
          placeholder="chat name"
        />
        <input
          value={meta.title}
          onChange={(e) => {
            const title = e.target.value;
            setReportMeta(chatId, { ...meta, title });
            // the report title drives the chat name in the sidebar
            updateTitle(chatId, title);
          }}
          className="min-w-48 flex-1 rounded-lg px-2 py-1 text-lg font-semibold outline-none hover:bg-neutral-50 focus:bg-neutral-50"
          title="Report title (editable)"
          placeholder="Report title"
        />
        <input
          value={meta.author}
          onChange={(e) =>
            setReportMeta(chatId, { ...meta, author: e.target.value })
          }
          className="w-44 rounded-lg px-2 py-1 text-sm text-neutral-600 outline-none hover:bg-neutral-50 focus:bg-neutral-50"
          title="Author (editable)"
          placeholder="author"
        />
        {mode === "view" ? (
          <>
            <button
              onClick={() => setMode("edit")}
              className="rounded-lg bg-black px-3 py-1.5 text-xs text-white"
            >
              ✏️ Edit report
            </button>
            {pdfUrl && (
              <a
                href={pdfUrl}
                download
                className="rounded-lg border px-3 py-1.5 text-xs hover:bg-neutral-50"
                title="Download PDF version"
              >
                ⬇ PDF
              </a>
            )}
            {docxUrl && (
              <a
                href={docxUrl}
                download
                className="rounded-lg border px-3 py-1.5 text-xs hover:bg-neutral-50"
                title="Download Word version"
              >
                ⬇ DOCX
              </a>
            )}
            {renderUrl && (
              <a
                href={`/exec/report-${chatId}/doc.qmd`}
                download
                className="rounded-lg border px-3 py-1.5 text-xs hover:bg-neutral-50"
                title="Download the assembled Quarto source (.qmd)"
              >
                ⬇ QMD
              </a>
            )}
          </>
        ) : (
          <button
            onClick={() => {
              setMode("view");
              render(); // recompile after edits
            }}
            disabled={rendering}
            className="rounded-lg bg-black px-3 py-1.5 text-xs text-white disabled:opacity-40"
          >
            {rendering ? "Rendering..." : "▶ Render Quarto report"}
          </button>
        )}
        <button
          onClick={onBack}
          className="rounded-lg border px-3 py-1.5 text-xs hover:bg-neutral-50"
        >
          Back to chat
        </button>
      </header>

      {mode === "view" ? (
        <div className="flex flex-1 flex-col overflow-hidden">
          {rendering && !renderUrl && (
            <p className="p-4 text-sm text-neutral-400">Compiling the Quarto report...</p>
          )}
          {error && (
            <p className="m-4 whitespace-pre-wrap rounded-lg bg-red-50 p-3 text-xs text-red-600">
              {error}
            </p>
          )}
          {renderUrl && (
            <iframe src={renderUrl} className="w-full flex-1 border-0" title="Quarto report" />
          )}
        </div>
      ) : (
        <div className="flex-1 overflow-y-auto">
          <div className="mx-auto max-w-3xl p-6">
            {/* python variables of the conversation */}
            <p className="mb-2 text-xs font-semibold uppercase text-neutral-400">
              Python variables (used in blocks via &#123;&#123;name&#125;&#125;)
            </p>
            <div className="flex flex-col gap-2">
              {vars.map((v) => (
                <div key={v.name} className="flex items-center gap-2">
                  <span className="w-40 rounded-lg border bg-white px-2 py-1 font-mono text-xs">
                    {v.name}
                  </span>
                  <input
                    value={v.value}
                    onChange={(e) =>
                      setChatVar(chatId, { name: v.name, value: e.target.value })
                    }
                    className="flex-1 rounded-lg border px-2 py-1 font-mono text-xs outline-none focus:border-neutral-400"
                    placeholder="value (e.g. 12.5)"
                  />
                  <button
                    onClick={() => removeChatVar(chatId, v.name)}
                    className="rounded border px-2 py-0.5 text-xs text-red-500 hover:bg-red-50"
                  >
                    ✕
                  </button>
                </div>
              ))}
              <div className="flex items-center gap-2">
                <input
                  onKeyDown={(e) => {
                    if (e.key === "Enter") {
                      const name = e.currentTarget.value.trim();
                      if (/^[A-Za-z_][A-Za-z0-9_]*$/.test(name)) {
                        setChatVar(chatId, { name, value: "" });
                        e.currentTarget.value = "";
                      }
                    }
                  }}
                  className="w-40 rounded-lg border bg-neutral-50 px-2 py-1 font-mono text-xs outline-none focus:border-neutral-400"
                  placeholder="+ variable name, Enter"
                />
                <span className="text-xs text-neutral-400">
                  add a variable, then reference it in any block as {"{{name}}"}
                </span>
              </div>
            </div>

            {/* description block (first) */}
            <p className="mb-2 text-xs font-semibold uppercase text-neutral-400">
              Block 1 — description of the document
            </p>
            <textarea
              value={meta.description}
              onChange={(e) =>
                setReportMeta(chatId, { ...meta, description: e.target.value })
              }
              placeholder="Describe the document: purpose, scope, method..."
              rows={4}
              className="w-full rounded-xl border p-3 text-sm outline-none focus:border-neutral-400"
            />

            {/* artifact blocks */}
            <p className="mb-2 mt-6 text-xs font-semibold uppercase text-neutral-400">
              Canvas blocks (chat artifacts)
            </p>
            {blocks.length === 0 && (
              <p className="text-sm text-neutral-400">
                No blocks yet. Open an artifact in the canvas: it is saved to
                the chat and becomes a block automatically.
              </p>
            )}
            <div className="flex flex-col gap-2">
              {blocks.map((b, i) => (
                <div
                  key={b}
                  className={`flex items-center gap-2 rounded-xl border px-4 py-3 ${
                    hidden.includes(b) ? "bg-neutral-50 opacity-50" : "bg-white"
                  }`}
                >
                  <span className="text-xs text-neutral-400">{i + 2}</span>
                  <span className={`flex-1 truncate text-sm font-medium ${hidden.includes(b) ? "line-through" : ""}`}>
                    📄 {b}
                  </span>
                  <button
                    onClick={() => toggleBlockHidden(chatId, b)}
                    className={`rounded border px-2 py-0.5 text-xs ${
                      hidden.includes(b)
                        ? "text-neutral-400 hover:bg-neutral-100"
                        : "text-neutral-600 hover:bg-neutral-50"
                    }`}
                    title={hidden.includes(b) ? "Hidden from the report (kept). Click to show." : "Visible. Click to hide from the report without deleting."}
                  >
                    {hidden.includes(b) ? "🚫" : "👁"}
                  </button>
                  <button
                    onClick={async () => {
                      const category = prompt(
                        `Publish "${b}" to the blog. Category? (energy | opinions | system)`,
                        "energy",
                      );
                      if (!category) return;
                      const t = prompt("Blog post title?", meta.title || b);
                      if (!t) return;
                      const desc = prompt("Short description (for the listing and social media)?");
                      const res = await fetch("/api/disseminate", {
                        method: "POST",
                        headers: { "content-type": "application/json" },
                        body: JSON.stringify({
                          chatId,
                          block: b,
                          category: category.trim().toLowerCase(),
                          title: t,
                          description: desc ?? undefined,
                          hashtags: ["#" + category.trim().toLowerCase(), "#EnergyTransition"],
                          draft: true,
                          vars,
                        }),
                      });
                      const d = (await res.json()) as { ok?: boolean; path?: string; error?: string };
                      alert(
                        d.ok
                          ? `Published as draft in:\n${d.path}\n(render + push from the my-website repo to go live)`
                          : `Publication failed: ${d.error}`,
                      );
                    }}
                    className="rounded border px-2 py-0.5 text-xs text-blue-600 hover:bg-blue-50"
                    title="Disseminate: publish this block as a blog post in my-website"
                  >
                    📣
                  </button>
                  </button>
                  <button
                    onClick={() => moveBlock(chatId, i, -1)}
                    disabled={i === 0}
                    className="rounded border px-2 py-0.5 text-xs hover:bg-neutral-50 disabled:opacity-30"
                    title="Move up"
                  >
                    ↑
                  </button>
                  <button
                    onClick={() => moveBlock(chatId, i, 1)}
                    disabled={i === blocks.length - 1}
                    className="rounded border px-2 py-0.5 text-xs hover:bg-neutral-50 disabled:opacity-30"
                    title="Move down"
                  >
                    ↓
                  </button>
                  <button
                    onClick={() => removeBlock(chatId, b)}
                    className="rounded border px-2 py-0.5 text-xs text-red-500 hover:bg-red-50"
                    title="Remove from report"
                  >
                    ✕
                  </button>
                </div>
              ))}
            </div>

            {addable.length > 0 && (
              <div className="mt-4">
                <p className="mb-2 text-xs font-semibold uppercase text-neutral-400">
                  Add a saved artifact as block
                </p>
                <div className="flex flex-wrap gap-2">
                  {addable.map((a) => (
                    <button
                      key={a}
                      onClick={() => addBlock(chatId, a)}
                      className="rounded-full border px-3 py-1 text-xs text-neutral-600 hover:bg-neutral-100"
                    >
                      + {a}
                    </button>
                  ))}
                </div>
              </div>
            )}

            {error && (
              <p className="mt-4 whitespace-pre-wrap rounded-lg bg-red-50 p-3 text-xs text-red-600">
                {error}
              </p>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
