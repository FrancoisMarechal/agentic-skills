"use client";

import { useEffect, useRef, useState } from "react";
import type { UIMessage } from "ai";
import { useChat } from "@ai-sdk/react";
import {
  AssistantRuntimeProvider,
  ThreadPrimitive,
  MessagePrimitive,
  ComposerPrimitive,
  useMessage,
  useThreadRuntime,
} from "@assistant-ui/react";
import {
  useAISDKRuntime,
  AssistantChatTransport,
} from "@assistant-ui/react-ai-sdk";
import { Markdown } from "./Markdown";
import { CanvasProvider, CanvasPanel, useCanvas } from "./Canvas";
import { StoreProvider, useStore, loadMsgs, saveMsgs } from "./Store";
import { Sidebar } from "./Sidebar";
import { ReportPage } from "./ReportPage";

function UserMessage() {
  return (
    <MessagePrimitive.Root className="mx-auto flex w-full max-w-2xl justify-end gap-3 px-4 py-2">
      <div className="max-h-40 overflow-y-auto rounded-2xl bg-neutral-100 px-4 py-2 text-sm whitespace-pre-wrap">
        <MessagePrimitive.Content />
      </div>
    </MessagePrimitive.Root>
  );
}

/** Card shown for a create_artifact tool call, with an "Open in Canvas" button. */
function ArtifactCard({
  args,
}: {
  args: { name?: string; content?: string };
}) {
  const { open } = useCanvas();
  if (!args?.name) {
    return <p className="text-xs text-neutral-400">Creating document...</p>;
  }
  return (
    <div className="mt-2 flex items-center gap-3 rounded-xl border px-4 py-3">
      <span className="text-sm">📄</span>
      <div className="flex-1 text-sm">
        <span className="font-medium">{args.name}</span>
        <span className="ml-2 text-xs text-neutral-400">
          {(args.content ?? "").length} chars · saved to artifacts/
        </span>
      </div>
      <button
        onClick={() =>
          open({ id: args.name!, name: args.name!, content: args.content ?? "" })
        }
        className="rounded-lg border px-3 py-1 text-xs hover:bg-neutral-50"
      >
        Open in Canvas
      </button>
    </div>
  );
}

type ExecutionBlock = {
  summary_md: string;
  skills_used: string[];
  questions: string[];
};

/**
 * Split the assistant text into (body, execution block). The block uses
 * :::execution / ::: markers; the JSON inside must be complete to be shown.
 */
function parseExecution(text: string): { body: string; exec: ExecutionBlock | null } {
  const start = text.indexOf(":::execution");
  if (start === -1) return { body: text, exec: null };
  const end = text.indexOf(":::", start + 12);
  if (end === -1) return { body: text.slice(0, start), exec: null }; // still streaming
  const jsonText = text.slice(start + 12, end).trim();
  try {
    const parsed = JSON.parse(jsonText) as ExecutionBlock;
    if (!parsed || typeof parsed.summary_md !== "string") throw new Error("bad");
    return {
      body: text.slice(0, start),
      exec: {
        summary_md: parsed.summary_md,
        skills_used: parsed.skills_used ?? [],
        questions: parsed.questions ?? [],
      },
    };
  } catch {
    return { body: text, exec: null }; // malformed: show raw
  }
}

/** Collapsible, non-editable execution summary card. */
function TaskSummaryCard({ exec }: { exec: ExecutionBlock }) {
  const [open, setOpen] = useState(false);
  const wiki = "https://francoismarechal.github.io/agentic-skills/skills";
  return (
    <div className="mt-3">
      <button
        onClick={() => setOpen(!open)}
        className="flex w-full items-center gap-1 rounded-xl border bg-neutral-50 px-4 py-2 text-left text-xs font-semibold text-neutral-500 hover:bg-neutral-100"
      >
        <span>{open ? "▾" : "▸"}</span>
        <span>Execution summary</span>
        <span className="font-normal text-neutral-400">
          ({exec.skills_used.length} skill{exec.skills_used.length === 1 ? "" : "s"})
        </span>
      </button>
      {open && (
        <div className="rounded-b-xl border border-t-0 bg-neutral-50 px-4 py-3">
          <div className="text-sm">
            <Markdown>{exec.summary_md}</Markdown>
          </div>
          {exec.skills_used.length > 0 && (
            <p className="mt-2 flex flex-wrap items-center gap-1.5 text-xs text-neutral-500">
              <span>Skills used:</span>
              {exec.skills_used.map((s) => (
                <a
                  key={s}
                  href={`${wiki}/${s}.html`}
                  target="_blank"
                  rel="noreferrer"
                  className="rounded-full border bg-white px-2 py-0.5 text-blue-600 hover:underline"
                  title="Skill wiki page"
                >
                  {s}
                </a>
              ))}
            </p>
          )}
        </div>
      )}
    </div>
  );
}

/** Clickable next-user-command chips (outside the summary card). */
function NextCommands({ commands }: { commands: string[] }) {
  const thread = useThreadRuntime();
  if (commands.length === 0) return null;
  return (
    <div className="mt-3 flex flex-col gap-2">
      <p className="text-xs font-semibold text-neutral-500">Next commands:</p>
      {commands.map((c) => (
        <button
          key={c}
          onClick={() => thread.append(c)}
          className="rounded-xl border bg-white px-3 py-2 text-left text-sm text-neutral-600 hover:border-neutral-400 hover:bg-neutral-50"
        >
          {c}
        </button>
      ))}
    </div>
  );
}

function AssistantMessage() {
  const { open } = useCanvas();
  const fullText = useMessage((m) =>
    m.content
      .filter((p) => p.type === "text")
      .map((p) => (p as { text?: string }).text ?? "")
      .join("\n"),
  );

  const openDraftInCanvas = (body: string) => {
    const stamp = new Date().toISOString().slice(0, 16).replace("T", "-");
    open({ id: `draft-${stamp}`, name: `draft ${stamp}`, content: body });
  };

  return (
    <MessagePrimitive.Root className="mx-auto flex w-full max-w-2xl gap-3 px-4 py-2">
      <div className="text-sm">
        <MessagePrimitive.Parts
          components={{
            Text: ({ text }) => {
              // hide the raw :::execution block (rendered as cards below)
              const cut = text.indexOf(":::execution");
              return <Markdown>{cut === -1 ? text : text.slice(0, cut)}</Markdown>;
            },
            tools: {
              by_name: {
                create_artifact: (props) => (
                  <ArtifactCard args={props.args as { name?: string; content?: string }} />
                ),
              },
            },
          }}
        />
        <MessagePrimitive.Error className="mt-1 block rounded-lg bg-red-50 px-3 py-1 text-xs text-red-600" />
        {(() => {
          const { exec } = parseExecution(fullText);
          return (
            <>
              {exec && <TaskSummaryCard exec={exec} />}
              {exec && <NextCommands commands={exec.questions} />}
              {fullText.trim().length > 0 && (
                <div className="mt-1">
                  <button
                    onClick={() =>
                      openDraftInCanvas(parseExecution(fullText).body)
                    }
                    className="rounded-lg border px-2 py-1 text-xs text-neutral-500 hover:bg-neutral-50"
                  >
                    ✏️ Open draft in Canvas
                  </button>
                </div>
              )}
            </>
          );
        })()}
      </div>
    </MessagePrimitive.Root>
  );
}

/** Status bar: what the system is doing right now. */
function StatusBar() {
  return (
    <div className="mx-auto flex w-full max-w-2xl items-center gap-2 px-4 pb-1 text-xs text-neutral-500">
      <ThreadPrimitive.If running>
        <span className="inline-flex items-center gap-1.5 text-blue-600">
          <span className="h-2 w-2 animate-pulse rounded-full bg-blue-600" />
          Working on your request...
        </span>
      </ThreadPrimitive.If>
      <ThreadPrimitive.If running={false}>
        <span className="inline-flex items-center gap-1.5">
          <span className="h-2 w-2 rounded-full bg-green-600" />
          Ready — waiting for your input
        </span>
      </ThreadPrimitive.If>
    </div>
  );
}

const STARTER_SUGGESTIONS = [
  "Which skills do you have and what are their activation triggers?",
  "Route this request: I need to write a technical report from my journal.",
  "Explain the three-tier architecture of the skills platform.",
];

/** Hidden file input + paperclip button: uploads a file into the chat. */
function UploadButton() {
  const thread = useThreadRuntime();
  const [busy, setBusy] = useState(false);

  const onFile = async (file: File) => {
    setBusy(true);
    try {
      const isText =
        /^(text\/|application\/(json|xml|yaml|x-yml|javascript|typescript|sql))/.test(file.type) ||
        /\.(md|txt|csv|tsv|json|yaml|yml|bib|py|js|ts|qmd|org|tex)$/i.test(file.name);
      const MAX = 2_000_000; // 2 MB readable
      const slice = file.slice(0, MAX);
      let body: string;
      const isPdf = file.type === "application/pdf" || /\.pdf$/i.test(file.name);
      const isImage = file.type.startsWith("image/");
      if (isPdf || isImage) {
        // PDFs and images are processed server-side (text extraction /
        // vision transcription) before entering the conversation
        const buf = new Uint8Array(await file.arrayBuffer());
        let bin = "";
        for (const b of buf) bin += String.fromCharCode(b);
        setBusy(true);
        const res = await fetch("/api/files/process", {
          method: "POST",
          headers: { "content-type": "application/json" },
          body: JSON.stringify({ name: file.name, mime: file.type, data: btoa(bin) }),
        });
        const d = (await res.json()) as { ok?: boolean; text?: string; error?: string };
        thread.append(
          d.ok && d.text
            ? `[ATTACHED FILE: ${file.name} (${file.type}, ${file.size} bytes — ${isPdf ? "text extracted from PDF" : "image transcribed by vision"})]\n\n${d.text}`
            : `[ATTACHED FILE: ${file.name} — PROCESSING ERROR: ${d.error ?? "unknown"}]`,
        );
      } else if (isText) {
        body = await slice.text();
        thread.append(
          `[ATTACHED FILE: ${file.name} (${file.type || "text"}, ${file.size} bytes)]\n\n\`\`\`\n${body}\n\`\`\``,
        );
      } else {
        const buf = new Uint8Array(await slice.arrayBuffer());
        let bin = "";
        for (const b of buf) bin += String.fromCharCode(b);
        body = btoa(bin);
        thread.append(
          `[ATTACHED FILE: ${file.name} (${file.type}, ${file.size} bytes, base64-encoded)]\n\n\`\`\`\n${body.slice(0, 5000)}\n\`\`\`\n(base64 truncated for display — the file is available to process)`,
        );
      }
    } finally {
      setBusy(false);
    }
  };

  return (
    <label className="cursor-pointer rounded-xl px-2 py-2 text-neutral-400 hover:text-black" title="Upload a file">
      {busy ? "…" : "📎"}
      <input
        type="file"
        className="hidden"
        onChange={(e) => {
          const f = e.target.files?.[0];
          if (f) onFile(f);
          e.target.value = "";
        }}
      />
    </label>
  );
}

function ThreadArea() {
  return (
    <main className="flex min-w-0 flex-1 flex-col">
      <ThreadPrimitive.Root className="flex flex-1 flex-col overflow-hidden">
        <ThreadPrimitive.Viewport className="flex-1 overflow-y-auto py-4">
          <ThreadPrimitive.Empty>
            <div className="mx-auto max-w-2xl px-4 py-8 text-center">
              <p className="text-neutral-400">
                How can I help? The assistant routes your request to one of
                the agentic skills.
              </p>
              <div className="mt-4 flex flex-col gap-2">
                {STARTER_SUGGESTIONS.map((s) => (
                  <ThreadPrimitive.Suggestion
                    key={s}
                    prompt={s}
                    send
                    className="rounded-xl border px-4 py-2 text-left text-sm text-neutral-600 hover:border-neutral-400 hover:bg-neutral-50"
                  >
                    {s}
                  </ThreadPrimitive.Suggestion>
                ))}
              </div>
            </div>
          </ThreadPrimitive.Empty>
          <ThreadPrimitive.Messages
            components={{ UserMessage, AssistantMessage }}
          />
          {/* server activity animation while the model runs tools */}
          <ThreadPrimitive.If running>
            <div className="mx-auto flex w-full max-w-2xl items-center gap-3 px-4 py-3">
              <span className="relative flex h-4 w-4 shrink-0">
                <span className="absolute inline-flex h-4 w-4 animate-ping rounded-full bg-blue-400 opacity-60" />
                <span className="inline-flex h-4 w-4 animate-spin rounded-full border-2 border-blue-200 border-t-blue-600" />
              </span>
              <div className="flex-1">
                <p className="text-sm font-medium text-blue-600">
                  Running actions on the server…
                </p>
                <div className="mt-1 h-1 w-full overflow-hidden rounded-full bg-neutral-100">
                  <div className="h-full w-1/3 animate-pulse rounded-full bg-blue-500" />
                </div>
              </div>
            </div>
          </ThreadPrimitive.If>
        </ThreadPrimitive.Viewport>

        <div className="pb-4">
          <StatusBar />
          <div className="mx-auto w-full max-w-2xl px-4">
            <ComposerPrimitive.Root className="flex items-end gap-2 rounded-2xl border p-2">
              <UploadButton />
              <ComposerPrimitive.Input
                autoFocus
                placeholder="Write a message..."
                className="h-10 flex-1 resize-none bg-transparent px-2 text-sm outline-none placeholder:text-neutral-400"
                rows={1}
              />
              <ThreadPrimitive.If running={false}>
                <ComposerPrimitive.Send className="rounded-xl bg-black px-4 py-2 text-sm text-white disabled:opacity-30">
                  Send
                </ComposerPrimitive.Send>
              </ThreadPrimitive.If>
              <ThreadPrimitive.If running>
                <ComposerPrimitive.Cancel className="rounded-xl border px-4 py-2 text-sm">
                  Stop
                </ComposerPrimitive.Cancel>
              </ThreadPrimitive.If>
            </ComposerPrimitive.Root>
          </div>
        </div>
      </ThreadPrimitive.Root>
    </main>
  );
}

/** Full-page Quarto render view, with the canvas edit button underneath. */
function RenderPage() {
  const { renderView, open, closeRender, save } = useCanvas();
  const [opening, setOpening] = useState(false);
  if (!renderView) return null;

  const editInCanvas = async () => {
    setOpening(true);
    await save(); // persist the rendered content before editing
    await open(
      { id: renderView.name, name: renderView.name, content: renderView.content },
      { skipRender: true }, // editing, not opening: no re-render loop
    );
    setOpening(false);
    closeRender();
  };

  return (
    <main className="flex flex-1 flex-col overflow-hidden">
      <header className="flex items-center gap-3 border-b px-6 py-3">
        <h1 className="flex-1 truncate text-lg font-semibold">{renderView.name}</h1>
        <span className="text-xs text-neutral-400">Quarto render</span>
        <a
          href={renderView.url}
          target="_blank"
          rel="noreferrer"
          className="text-xs text-blue-600 hover:underline"
        >
          open in new tab
        </a>
      </header>
      <iframe src={renderView.url} className="w-full flex-1 border-0" title="Quarto render" />
      <footer className="flex items-center gap-3 border-t px-6 py-3">
        <button
          onClick={editInCanvas}
          disabled={opening}
          className="rounded-xl bg-black px-4 py-2 text-sm text-white disabled:opacity-40"
        >
          {opening ? "Opening..." : "✏️ Edit in Canvas"}
        </button>
        <button
          onClick={closeRender}
          className="rounded-xl border px-4 py-2 text-sm hover:bg-neutral-50"
        >
          Back to chat
        </button>
        <span className="ml-auto text-xs text-neutral-400">
          edits are saved to the chat artifacts folder
        </span>
      </footer>
    </main>
  );
}

/** Main area switch: single-artifact Quarto render page, or the chat thread. */
function MainArea() {
  const { renderView } = useCanvas();
  return renderView ? <RenderPage /> : <ThreadArea />;
}

function ChatShell() {
  const { store, updateTitle, addBlock } = useStore();
  const gitTimer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const activeChatId = store.activeChatId;
  const [activeReport, setActiveReport] = useState<string | null>(null);

  const [transport] = useState(() => new AssistantChatTransport());
  const chat = useChat({
    id: "skills-ui",
    api: "/api/chat",
    messages: [],
    transport,
  });
  const runtime = useAISDKRuntime(chat);

  // wire the transport to the runtime (as the bridge's useChatRuntime does)
  const wired = useRef(false);
  if (!wired.current) {
    transport.setRuntime(runtime);
    wired.current = true;
  }

  // persist messages whenever they change
  useEffect(() => {
    if (chat.messages.length > 0) {
      saveMsgs(activeChatId, chat.messages);
      const firstUser = chat.messages.find((m) => m.role === "user");
      const text =
        firstUser?.parts?.find((p) => p.type === "text")?.text ?? "";
      const title = text.slice(0, 40).trim();
      const chat0 = store.chats.find((c) => c.id === activeChatId);
      if (title && chat0 && (chat0.title === "New chat" || chat0.title === "")) {
        updateTitle(activeChatId, title);
      }
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [chat.messages]);

  // git sync: debounced push of the conversation after every save,
  // for chats the user opted in (repo path configured in the sidebar)
  const syncGit = async () => {
    const meta = store.reportMeta?.[activeChatId];
    if (!store.gitRepoPath || !store.gitChats.includes(activeChatId)) return;
    try {
      const res = await fetch("/api/git/sync", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({
          chatId: activeChatId,
          repoPath: store.gitRepoPath,
          title: store.chats.find((c) => c.id === activeChatId)?.title,
          messages: chat.messages as UIMessage[],
          meta,
          vars: store.chatVars?.[activeChatId] ?? [],
          blockOrder: store.blockOrder[activeChatId] ?? [],
        }),
      });
      const data = (await res.json()) as { ok?: boolean; error?: string };
      if (!data.ok) console.error("[git sync]", data.error);
    } catch (e) {
      console.error("[git sync]", String(e));
    }
  };

  useEffect(() => {
    if (chat.messages.length === 0) return;
    if (!store.gitRepoPath || !store.gitChats.includes(activeChatId)) return;
    if (gitTimer.current) clearTimeout(gitTimer.current);
    gitTimer.current = setTimeout(() => syncGit(), 4000); // debounce saves
    return () => {
      if (gitTimer.current) clearTimeout(gitTimer.current);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [chat.messages, activeChatId, store.gitRepoPath, store.gitChats]);

  // restore messages when switching chats
  useEffect(() => {
    const msgs = loadMsgs(activeChatId);
    chat.setMessages(msgs as never);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [activeChatId]);

  return (
    <AssistantRuntimeProvider runtime={runtime}>
      <CanvasProvider
        chatId={activeChatId}
        onSaved={(name) => {
          addBlock(activeChatId, name);
          // an artifact save is also a save worth pushing (debounced path)
          if (gitTimer.current) clearTimeout(gitTimer.current);
          gitTimer.current = setTimeout(() => syncGit(), 2000);
        }}
      >
        <div className="flex h-screen">
          <Sidebar activeReport={activeReport} onOpenReport={setActiveReport} />

          {activeReport ? (
            <ReportPage chatId={activeReport} onBack={() => setActiveReport(null)} />
          ) : (
            <MainArea />
          )}

          <CanvasPanel />
        </div>
      </CanvasProvider>
    </AssistantRuntimeProvider>
  );
}

export function Chat() {
  return (
    <StoreProvider>
      <ChatShell />
    </StoreProvider>
  );
}
