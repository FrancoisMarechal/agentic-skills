"use client";

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useRef,
  useState,
  type ReactNode,
} from "react";
import { Markdown } from "./Markdown";
import { useStore } from "./Store";

export type Artifact = {
  id: string;
  name: string;
  content: string;
};

export type RenderView = {
  name: string;
  content: string;
  url: string;
};

type CanvasState = {
  artifact: Artifact | null;
  chatId: string;
  renderView: RenderView | null;
  dirty: boolean;
  saving: boolean;
  error: string | null;
  lastSaved: string | null;
  open: (a: Artifact, opts?: { skipRender?: boolean }) => Promise<void>;
  close: () => void;
  openRender: (v: RenderView) => void;
  closeRender: () => void;
  setContent: (content: string) => void;
  save: () => Promise<void>;
};

const CanvasContext = createContext<CanvasState | null>(null);

/** Same slugification as the server (lib/artifacts.ts). */
function slugify(name: string): string {
  return (
    name
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, "-")
      .replace(/^-+|-+$/g, "")
      .slice(0, 64) || "artifact"
  );
}

export function useCanvas(): CanvasState {
  const ctx = useContext(CanvasContext);
  if (!ctx) throw new Error("useCanvas must be used inside CanvasProvider");
  return ctx;
}

export function CanvasProvider({
  children,
  chatId,
  onSaved,
}: {
  children: ReactNode;
  chatId: string;
  onSaved?: (name: string) => void;
}) {
  const { store } = useStore();
  const varsFor = useCallback(
    (id: string) => store.chatVars?.[id] ?? [],
    [store.chatVars],
  );
  const [artifact, setArtifact] = useState<Artifact | null>(null);
  const [renderView, setRenderView] = useState<RenderView | null>(null);
  const [dirty, setDirty] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [lastSaved, setLastSaved] = useState<string | null>(null);

  /**
   * Open an artifact in the canvas. If a saved version exists on the server
   * (artifacts/<name>.md), it wins over the content passed in (which may be
   * the original tool-call content from an older message).
   */
  const open = useCallback(async (a: Artifact, opts?: { skipRender?: boolean }) => {
    setArtifact(a);
    setDirty(false);
    setError(null);
    setLastSaved(null);
    let loaded = false;
    try {
      const res = await fetch(
        `/api/artifacts?chatId=${encodeURIComponent(chatId)}&name=${encodeURIComponent(slugify(a.name))}`,
      );
      if (res.ok) {
        const data = (await res.json()) as { ok?: boolean; content?: string };
        if (data.ok && typeof data.content === "string") {
          setArtifact((prev) => (prev ? { ...prev, content: data.content! } : prev));
          setLastSaved("loaded saved version");
          loaded = true;
        }
      }
    } catch {
      // ignore fetch errors
    }
    if (!loaded && a.content.trim().length > 0) {
      // first open: store the content in the chat folder so the piece
      // becomes a report block immediately
      try {
        const res = await fetch("/api/artifacts", {
          method: "POST",
          headers: { "content-type": "application/json" },
          body: JSON.stringify({ name: a.name, content: a.content, chatId }),
        });
        const data = (await res.json()) as { ok?: boolean; name?: string };
        if (data.ok && data.name) onSaved?.(data.name);
      } catch {
        // ignore: user can still click Save
      }
    }
    // auto-render: opening a canvas piece compiles it with Quarto right away
    // and shows the render (with the Edit button) in the main page
    if (!opts?.skipRender && a.content.trim().length > 0) {
      try {
        const res = await fetch("/api/artifacts/render", {
          method: "POST",
          headers: { "content-type": "application/json" },
          body: JSON.stringify({
            name: a.name,
            content: a.content,
            chatId,
            vars: varsFor(chatId),
          }),
        });
        const data = (await res.json()) as { ok?: boolean; url?: string };
        if (data.ok && data.url) {
          openRender({
            name: a.name,
            content: a.content,
            url: data.url + "?t=" + Date.now(),
          });
          close();
        }
      } catch {
        // render failed: stay in the canvas edit view
      }
    }
  }, [chatId, onSaved]);

  const close = useCallback(() => setArtifact(null), []);

  const openRender = useCallback((v: RenderView) => setRenderView(v), []);
  const closeRender = useCallback(() => setRenderView(null), []);

  const setContent = useCallback((content: string) => {
    setArtifact((prev) => (prev ? { ...prev, content } : prev));
    setDirty(true);
  }, []);

  // auto-save: every canvas edit is persisted (debounced) so the block
  // saved for the report always matches what is on screen
  useEffect(() => {
    if (!dirty) return;
    const t = setTimeout(() => {
      save();
    }, 3000);
    return () => clearTimeout(t);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [dirty]);

  const save = useCallback(async () => {
    if (!artifact) return;
    setSaving(true);
    setError(null);
    try {
      const res = await fetch("/api/artifacts", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ name: artifact.name, content: artifact.content, chatId }),
      });
      const data = (await res.json()) as { ok?: boolean; path?: string; error?: string };
      if (!res.ok || !data.ok) throw new Error(data.error ?? `HTTP ${res.status}`);
      setDirty(false);
      setLastSaved(new Date().toLocaleTimeString());
      onSaved?.(data.name ?? artifact.name);
    } catch (e) {
      setError(String(e));
    } finally {
      setSaving(false);
    }
  }, [artifact, chatId, onSaved]);

  return (
    <CanvasContext.Provider
      value={{ artifact, chatId, renderView, dirty, saving, error, lastSaved, open, close, openRender, closeRender, setContent, save }}
    >
      {children}
    </CanvasContext.Provider>
  );
}

/** Split an artifact into text and python-chunk segments for the preview. */
function splitSegments(
  content: string,
): { kind: "text" | "py"; text: string }[] {
  const segs: { kind: "text" | "py"; text: string }[] = [];
  const re = /```{python}\r?\n([\s\S]*?)```/g;
  let last = 0;
  let m: RegExpExecArray | null;
  while ((m = re.exec(content))) {
    if (m.index > last) segs.push({ kind: "text", text: content.slice(last, m.index) });
    segs.push({ kind: "py", text: m[1] });
    last = m.index + m[0].length;
  }
  if (last < content.length) segs.push({ kind: "text", text: content.slice(last) });
  return segs;
}

/** Preview of an executable artifact: markdown + python chunks with outputs.
 * Text segments show the chat's variables substituted ({{name}} → value). */
function ExecPreview({
  content,
  artifactName,
  chatId,
}: {
  content: string;
  artifactName: string;
  chatId: string;
}) {
  const { store } = useStore();
  const vars = store.chatVars?.[chatId] ?? [];
  const [running, setRunning] = useState(false);
  const [results, setResults] = useState<
    { stdout: string; error: string | null; figures: string[] }[] | null
  >(null);
  const [runError, setRunError] = useState<string | null>(null);

  const run = async () => {
    setRunning(true);
    setRunError(null);
    try {
      const res = await fetch("/api/artifacts/execute", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ name: artifactName, content, vars }),
      });
      const data = (await res.json()) as {
        ok?: boolean;
        error?: string;
        chunks?: { stdout: string; error: string | null; figures: string[] }[];
      };
      if (!data.ok) throw new Error(data.error ?? "execution failed");
      setResults(data.chunks ?? []);
    } catch (e) {
      setRunError(String(e));
    } finally {
      setRunning(false);
    }
  };

  // substitute {{name}} in text segments for display
  const substituteText = (text: string) =>
    vars.reduce(
      (acc, v) =>
        v.name
          ? acc.replace(
              new RegExp(`\\{\\{\\s*${v.name.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}\\s*\\}\\}`, "g"),
              v.value,
            )
          : acc,
      text,
    );

  const segments = splitSegments(content);
  const pyIndices = segments.map((s, i) => (s.kind === "py" ? i : -1)).filter((i) => i >= 0);
  let pyCount = -1;

  return (
    <div className="flex flex-col gap-3 p-4 text-sm">
      {segments.map((seg, i) => {
        if (seg.kind === "text") {
          if (!seg.text.trim()) return null;
          return <Markdown key={i}>{substituteText(seg.text)}</Markdown>;
        }
        pyCount += 1;
        const idx = pyCount;
        const res = results?.[idx];
        return (
          <div key={i} className="rounded-xl border">
            <div className="flex items-center justify-between border-b px-3 py-1 text-xs text-neutral-500">
              <span>python chunk {idx + 1}</span>
              {idx === pyIndices.length - 1 && (
                <button
                  onClick={run}
                  disabled={running}
                  className="rounded-md bg-black px-2 py-0.5 text-white disabled:opacity-40"
                >
                  {running ? "Running..." : "▶ Run"}
                </button>
              )}
            </div>
            <pre className="overflow-x-auto p-3 text-xs">
              <code>{seg.text}</code>
            </pre>
            {(res || runError) && (
              <div className="border-t px-3 py-2 text-xs">
                {res?.stdout && <pre className="whitespace-pre-wrap">{res.stdout}</pre>}
                {res?.figures.map((f) => (
                  <img key={f} src={f} alt="figure" className="mt-2 max-w-full rounded-lg" />
                ))}
                {(res?.error || runError) && (
                  <p className="whitespace-pre-wrap text-red-600">
                    {res?.error ?? runError}
                  </p>
                )}
                {res && !res.error && !res.stdout && res.figures.length === 0 && (
                  <p className="text-neutral-400">executed — no output</p>
                )}
              </div>
            )}
          </div>
        );
      })}
    </div>
  );
}

/** Quarto rendering of the artifact: renders and shows the result in the main page. */
function QuartoRender({ content, artifactName }: { content: string; artifactName: string }) {
  const [running, setRunning] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const { openRender, close, chatId } = useCanvas();
  const { store } = useStore();
  const vars = store.chatVars?.[chatId] ?? [];

  const render = async () => {
    setRunning(true);
    setError(null);
    try {
      const res = await fetch("/api/artifacts/render", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ name: artifactName, content, vars }),
      });
      const data = (await res.json()) as { ok?: boolean; url?: string; error?: string };
      if (!data.ok || !data.url) throw new Error(data.error ?? "render failed");
      openRender({
        name: artifactName,
        content,
        url: data.url + "?t=" + Date.now(),
      });
      close(); // the result takes over the main page
    } catch (e) {
      setError(String(e));
    } finally {
      setRunning(false);
    }
  };

  return (
    <div className="flex h-full flex-col items-center justify-center gap-3 p-8 text-sm text-neutral-500">
      <button
        onClick={render}
        disabled={running}
        className="rounded-lg bg-black px-4 py-2 text-white disabled:opacity-40"
      >
        {running ? "Rendering with Quarto..." : "▶ Render Quarto in main page"}
      </button>
      {error && <p className="max-w-md text-red-600">{error.slice(0, 300)}</p>}
    </div>
  );
}

/** Right-side canvas panel: edit an artifact and save it to the artifacts folder. */
export function CanvasPanel() {
  const { artifact, chatId, dirty, saving, error, lastSaved, close, setContent, save } = useCanvas();
  const [view, setView] = useState<"edit" | "preview" | "quarto">("edit");

  // text selection in the edit view, for the "ask LLM" flow
  const taRef = useRef<HTMLTextAreaElement | null>(null);
  const [selection, setSelection] = useState<{
    start: number;
    end: number;
    text: string;
    x: number;
    y: number;
  } | null>(null);
  const [question, setQuestion] = useState("");
  // ask-LLM review state: the answer is proposed as a replacement for the
  // selection, with accept (replace) / reject (keep original) buttons
  const [askState, setAskState] = useState<{
    selectedText: string;
    pending: boolean;
    answer: string | null;
    error: string | null;
  } | null>(null);

  const syncSelection = () => {
    const ta = taRef.current;
    if (ta && ta.selectionStart !== ta.selectionEnd) {
      // caret coordinates of the selection end (mirror technique), to
      // place the ask-LLM overlay right below the selected passage
      const div = document.createElement("div");
      const cs = getComputedStyle(ta);
      for (const p of [
        "fontFamily", "fontSize", "fontWeight", "lineHeight", "letterSpacing",
        "padding", "border", "boxSizing", "width",
      ]) {
        div.style[p] = cs[p];
      }
      div.style.position = "absolute";
      div.style.visibility = "hidden";
      div.style.whiteSpace = "pre-wrap";
      div.style.wordWrap = "break-word";
      div.textContent = ta.value.slice(0, ta.selectionEnd);
      const span = document.createElement("span");
      span.textContent = ta.value.slice(ta.selectionEnd) || ".";
      div.appendChild(span);
      document.body.appendChild(div);
      const x = span.offsetLeft - ta.scrollLeft;
      const y = span.offsetTop - ta.scrollTop;
      document.body.removeChild(div);
      setSelection({
        start: ta.selectionStart,
        end: ta.selectionEnd,
        text: ta.value.slice(ta.selectionStart, ta.selectionEnd),
        x,
        y,
      });
    } else {
      setSelection(null);
    }
  };

  const askLlm = async () => {
    if (!selection || !question.trim()) return;
    const selectedText = artifact.content.slice(selection.start, selection.end);
    const context = artifact.content.slice(selection.end, selection.end + 2000);
    setAskState({ selectedText, pending: true, answer: null, error: null });
    setQuestion("");
    try {
      const res = await fetch("/api/ask", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({
          name: artifact.name,
          question: question.trim(),
          selection: selectedText,
          context,
        }),
      });
      const data = (await res.json()) as { ok?: boolean; answer?: string; error?: string };
      if (!data.ok || typeof data.answer !== "string") {
        throw new Error(data.error ?? "ask failed");
      }
      setAskState({ selectedText, pending: false, answer: data.answer, error: null });
    } catch (e) {
      setAskState({ selectedText, pending: false, answer: null, error: String(e) });
    }
  };

  const acceptAnswer = () => {
    if (!askState?.answer) return;
    // replace the first occurrence of the exact selected text (offsets may
    // have shifted since the question was asked)
    const idx = artifact.content.indexOf(askState.selectedText);
    if (idx === -1) {
      setAskState({ ...askState, error: "original selection not found anymore" });
      return;
    }
    setContent(
      artifact.content.slice(0, idx) +
        askState.answer +
        artifact.content.slice(idx + askState.selectedText.length),
    );
    setAskState(null);
    // the chosen version is saved immediately (not waiting for the
    // debounced auto-save), so the report recompiles on the final text
    setTimeout(() => saveRef.current(), 200);
  };

  const rejectAnswer = () => setAskState(null);

  // always-fresh save reference: accepting a version saves immediately,
  // so the closure must not capture a stale artifact
  const saveRef = useRef(save);
  useEffect(() => {
    saveRef.current = save;
  }, [save]);

  if (!artifact) return null;

  return (
    <aside className="flex w-1/2 min-w-[32rem] flex-col border-l">
      <header className="flex items-center gap-2 border-b px-4 py-2">
        <h2 className="flex-1 truncate text-sm font-semibold">{artifact.name}</h2>
        <div className="flex overflow-hidden rounded-lg border text-xs">
          <button
            onClick={() => setView("edit")}
            className={`px-3 py-1 ${view === "edit" ? "bg-black text-white" : ""}`}
          >
            Edit
          </button>
          <button
            onClick={() => setView("preview")}
            className={`px-3 py-1 ${view === "preview" ? "bg-black text-white" : ""}`}
          >
            Preview
          </button>
          <button
            onClick={() => setView("quarto")}
            className={`px-3 py-1 ${view === "quarto" ? "bg-black text-white" : ""}`}
          >
            Quarto
          </button>
        </div>
        <button
          onClick={save}
          disabled={saving}
          className="rounded-lg bg-black px-3 py-1 text-xs text-white disabled:opacity-40"
        >
          {saving ? "Saving..." : dirty ? "Save" : "Saved"}
        </button>
        <button onClick={close} className="px-2 text-neutral-400 hover:text-black" aria-label="Close canvas">
          ✕
        </button>
      </header>
      <div className="flex-1 overflow-y-auto">
        {view === "edit" ? (
          <div className="relative h-full">
            <textarea
              ref={taRef}
              value={artifact.content}
              onChange={(e) => {
                setContent(e.target.value);
                syncSelection();
              }}
              onSelect={syncSelection}
              onMouseUp={syncSelection}
              onKeyUp={syncSelection}
              className="h-full w-full resize-none p-4 font-mono text-sm outline-none"
              spellCheck={false}
            />
            {/* ask-LLM overlay: anchored at the left edge of the edit card,
                below the line of the selected passage (no overflow) */}
            {selection && !askState && (
              <div
                className="absolute z-10 w-96 max-w-[calc(100%-2rem)] rounded-xl border bg-white p-3 shadow-lg"
                style={{ top: selection.y + 22, left: 16 }}
              >
                <p className="mb-2 max-h-20 overflow-y-auto rounded-lg bg-neutral-50 px-2 py-1 font-mono text-xs whitespace-pre-wrap text-neutral-600">
                  {selection.text}
                </p>
                <div className="flex items-center gap-2">
                  <input
                    value={question}
                    onChange={(e) => setQuestion(e.target.value)}
                    onKeyDown={(e) => {
                      if (e.key === "Enter") askLlm();
                      if (e.key === "Escape") setSelection(null);
                    }}
                    autoFocus
                    placeholder="Ask the LLM about this selection..."
                    className="flex-1 rounded-lg border px-2 py-1 text-sm outline-none focus:border-neutral-400"
                  />
                  <button
                    onClick={askLlm}
                    disabled={!question.trim()}
                    className="rounded-lg bg-black px-3 py-1 text-xs text-white disabled:opacity-40"
                  >
                    Ask LLM
                  </button>
                </div>
              </div>
            )}
          </div>
        ) : view === "quarto" ? (
          <QuartoRender content={artifact.content} artifactName={artifact.name} />
        ) : (
          <ExecPreview content={artifact.content} artifactName={artifact.name} chatId={chatId} />
        )}
      </div>
      {view === "edit" && askState && (
        <div className="border-t bg-neutral-50 px-4 py-3">
          {askState.pending ? (
            <div className="flex items-center gap-3">
              <span className="relative flex h-4 w-4 shrink-0">
                <span className="absolute inline-flex h-4 w-4 animate-ping rounded-full bg-blue-400 opacity-60" />
                <span className="inline-flex h-4 w-4 animate-spin rounded-full border-2 border-blue-200 border-t-blue-600" />
              </span>
              <div className="flex-1">
                <p className="text-sm font-medium text-blue-600">
                  Working — the LLM is thinking about the selected passage…
                </p>
                <div className="mt-1 h-1 w-full overflow-hidden rounded-full bg-neutral-100">
                  <div className="h-full w-1/3 animate-pulse rounded-full bg-blue-500" />
                </div>
              </div>
            </div>
          ) : askState.error ? (
            <div className="flex items-center gap-3">
              <p className="flex-1 text-xs text-red-600">{askState.error}</p>
              <button onClick={rejectAnswer} className="rounded-lg border px-2 py-0.5 text-xs">
                Close
              </button>
            </div>
          ) : (
            <div>
              {/* side-by-side comparison, VS-Code style; both versions are
                  editable before choosing */}
              <div className="grid grid-cols-2 gap-2 text-xs">
                <div className="rounded-lg border bg-white p-2">
                  <p className="mb-1 font-semibold text-neutral-400">Original (editable)</p>
                  <textarea
                    value={askState.selectedText}
                    onChange={(e) =>
                      setAskState({ ...askState, selectedText: e.target.value })
                    }
                    className="h-40 w-full resize-none rounded border-neutral-100 bg-neutral-50 p-2 font-sans text-xs outline-none focus:border-neutral-400"
                    spellCheck={false}
                  />
                </div>
                <div className="rounded-lg border border-green-300 bg-green-50 p-2">
                  <p className="mb-1 font-semibold text-green-700">Proposed by LLM (editable)</p>
                  <textarea
                    value={askState.answer}
                    onChange={(e) =>
                      setAskState({ ...askState, answer: e.target.value })
                    }
                    className="h-40 w-full resize-none rounded border-green-200 bg-white p-2 font-sans text-xs outline-none focus:border-green-400"
                    spellCheck={false}
                  />
                </div>
              </div>
              <div className="mt-2 flex items-center gap-2">
                <button
                  onClick={acceptAnswer}
                  className="rounded-lg bg-green-700 px-3 py-1 text-xs text-white"
                >
                  ✓ Use the new version
                </button>
                <button
                  onClick={rejectAnswer}
                  className="rounded-lg border px-3 py-1 text-xs hover:bg-white"
                >
                  ✕ Keep the original
                </button>
              </div>
            </div>
          )}
        </div>
      )}
      <footer className="flex items-center gap-2 border-t px-4 py-1 text-xs text-neutral-500">
        <span>{dirty ? "Unsaved changes" : "All changes saved"}</span>
        {lastSaved && <span>· {lastSaved}</span>}
        {error && <span className="text-red-600">· error: {error}</span>}
        <span className="ml-auto">
          saved to <code>artifacts/{chatId}/{artifact.name}.md</code>
        </span>
      </footer>
    </aside>
  );
}
