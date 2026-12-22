"use client";

import { useStore, loadMsgs } from "./Store";

/** Left sidebar: projects, chat history, new chat, per-chat report button. */
export function Sidebar({
  activeReport,
  onOpenReport,
}: {
  activeReport: string | null;
  onOpenReport: (chatId: string | null) => void;
}) {
  const { store, setActiveChat, newChat, addProject, setGitRepoPath, toggleGitChat } = useStore();

  return (
    <aside className="flex w-64 shrink-0 flex-col border-r bg-neutral-50">
      <div className="flex items-center justify-between border-b px-4 py-3">
        <span className="text-sm font-semibold">Chats</span>
        <button
          onClick={() => {
            newChat(store.chats.find((c) => c.id === store.activeChatId)?.projectId ?? "p-default");
            onOpenReport(null);
          }}
          className="rounded-lg bg-black px-2 py-1 text-xs text-white"
        >
          + New chat
        </button>
      </div>

      <div className="flex-1 overflow-y-auto">
        {store.projects.map((p) => {
          const chats = store.chats.filter((c) => c.projectId === p.id);
          return (
            <div key={p.id} className="border-b border-neutral-200 py-2">
              <p className="px-4 text-xs font-semibold uppercase text-neutral-400">
                {p.name}
              </p>
              {chats.map((c) => {
                const active = c.id === store.activeChatId && !activeReport;
                return (
                  <div
                    key={c.id}
                    className={`group mx-2 mt-1 flex items-center gap-1 rounded-lg px-2 py-1.5 ${
                      active ? "bg-neutral-200" : "hover:bg-neutral-100"
                    }`}
                  >
                    <button
                      className="flex-1 truncate text-left text-sm"
                      onClick={() => {
                        setActiveChat(c.id);
                        onOpenReport(null);
                      }}
                      title={c.title}
                    >
                      {c.title}
                    </button>
                    <button
                      onClick={() => onOpenReport(c.id)}
                      className={`rounded px-1.5 py-0.5 text-xs ${
                        activeReport === c.id
                          ? "bg-black text-white"
                          : "text-neutral-400 opacity-0 group-hover:opacity-100 hover:bg-neutral-200"
                      }`}
                      title="Quarto report of this chat"
                    >
                      ▤
                    </button>
                    <button
                      onClick={() => toggleGitChat(c.id)}
                      className={`rounded px-1.5 py-0.5 text-xs ${
                        store.gitChats.includes(c.id)
                          ? "bg-green-100 text-green-700"
                          : "text-neutral-400 opacity-0 group-hover:opacity-100 hover:bg-neutral-200"
                      }`}
                      title={
                        store.gitChats.includes(c.id)
                          ? "Git auto-push enabled for this chat"
                          : "Enable git auto-push for this chat"
                      }
                    >
                      ⎇
                    </button>
                    <button
                      onClick={async () => {
                        const project =
                          store.projects.find((p) => p.id === c.projectId)?.name ??
                          "General";
                        // ensure the project org file exists
                        const ens = await fetch("/api/org-journal", {
                          method: "POST",
                          headers: { "content-type": "application/json" },
                          body: JSON.stringify({ action: "ensure", project }),
                        });
                        const e = (await ens.json()) as { ok?: boolean; created?: boolean };
                        // first time: integrate into the personal journal by include
                        if (e.ok && e.created) {
                          const topic = prompt(
                            `New org file for project "${project}". Topic number for the journal include (e.g. 04)?`,
                            "04",
                          );
                          if (topic) {
                            await fetch("/api/org-journal", {
                              method: "POST",
                              headers: { "content-type": "application/json" },
                              body: JSON.stringify({
                                action: "integrate",
                                project,
                                topic: topic.trim(),
                              }),
                            });
                          }
                        }
                        // summarize the conversation into the project journal
                        const raw = loadMsgs(c.id) as {
                          role?: string;
                          parts?: { type?: string; text?: string }[];
                        }[];
                        const messages = raw
                          .filter((m) => m.role === "user" || m.role === "assistant")
                          .map((m) => ({
                            role: m.role ?? "",
                            content: (m.parts ?? [])
                              .filter((p) => p.type === "text")
                              .map((p) => p.text ?? "")
                              .join(" "),
                          }));
                        if (messages.length === 0) {
                          alert("Nothing to journal in this conversation yet.");
                          return;
                        }
                        const res = await fetch("/api/org-journal", {
                          method: "POST",
                          headers: { "content-type": "application/json" },
                          body: JSON.stringify({
                            action: "summary",
                            project,
                            title: c.title,
                            messages,
                          }),
                        });
                        const d = (await res.json()) as { ok?: boolean; path?: string; error?: string };
                        alert(
                          d.ok
                            ? `Conversation summarized into:\n${d.path}\n(TODOs and tasks live in the same org file)`
                            : `Journaling failed: ${d.error}`,
                        );
                      }}
                      className="rounded px-1.5 py-0.5 text-xs text-neutral-400 opacity-0 group-hover:opacity-100 hover:bg-neutral-200"
                      title="Journal: summarize this conversation into the project org file"
                    >
                      📓
                    </button>
                    </button>
                  </div>
                );
              })}
            </div>
          );
        })}
      </div>

      <div className="flex flex-col gap-1 border-t px-4 py-3">
        <button
          onClick={() => {
            const name = prompt("Project name?");
            if (name?.trim()) addProject(name.trim());
          }}
          className="text-xs text-neutral-500 hover:underline"
        >
          + New project
        </button>
        <button
          onClick={() => {
            const p = prompt(
              "Git repo folder for the conversations (absolute path, must be a git repository with a remote):",
              store.gitRepoPath,
            );
            if (p !== null) setGitRepoPath(p.trim());
          }}
          className="truncate text-xs text-neutral-500 hover:underline"
          title={store.gitRepoPath || "No git repo configured"}
        >
          ⎇ Git repo: {store.gitRepoPath || "unset"}
        </button>
        <p className="text-[10px] leading-snug text-neutral-400">
          Chats with ⎇ enabled are committed and pushed to
          skills-ui/&lt;chat&gt;/ on every save.
        </p>
      </div>
    </aside>
  );
}
