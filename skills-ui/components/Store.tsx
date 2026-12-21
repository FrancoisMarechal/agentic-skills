"use client";

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useState,
  type ReactNode,
} from "react";

export type Project = { id: string; name: string };
export type ChatMeta = { id: string; title: string; projectId: string; createdAt: number };
export type ReportMeta = { title: string; author: string; description: string };
export type ChatVar = { name: string; value: string };

export type Store = {
  projects: Project[];
  chats: ChatMeta[];
  activeChatId: string;
  /** per-chat ordered list of artifact (block) names in the Quarto report */
  blockOrder: Record<string, string[]>;
  /** per-chat blocks hidden from the report (kept, but not rendered) */
  hiddenBlocks: Record<string, string[]>;
  /** per-chat report title (deduced from the first prompt) and description */
  reportMeta: Record<string, ReportMeta>;
  /** per-chat python variables usable in canvas blocks via {{name}} */
  chatVars: Record<string, ChatVar[]>;
  /** git integration: repo folder path and chats opted in to auto-push */
  gitRepoPath: string;
  gitChats: string[];
};

const KEY = "skills-ui-store-v1";
const MSG_PREFIX = "skills-ui-msgs-";

function loadStore(): Store {
  const fresh = (): Store => {
    const id = crypto.randomUUID();
    return {
      projects: [{ id: "p-default", name: "General" }],
      chats: [{ id, title: "New chat", projectId: "p-default", createdAt: Date.now() }],
      activeChatId: id,
      blockOrder: {},
      hiddenBlocks: {},
      reportMeta: {},
      chatVars: {},
      gitRepoPath: "",
      gitChats: [],
    };
  };
  try {
    const raw = localStorage.getItem(KEY);
    if (raw) {
      const s = JSON.parse(raw) as Partial<Store>;
      if (s.chats?.length) {
        // merge with defaults so stores saved by older app versions
        // (missing newer fields) never break the UI
        const base = fresh();
        return {
          ...base,
          ...s,
          blockOrder: { ...base.blockOrder, ...(s.blockOrder ?? {}) },
          hiddenBlocks: { ...base.hiddenBlocks, ...(s.hiddenBlocks ?? {}) },
          reportMeta: { ...base.reportMeta, ...(s.reportMeta ?? {}) },
          chatVars: { ...base.chatVars, ...(s.chatVars ?? {}) },
          gitChats: s.gitChats ?? [],
          gitRepoPath: s.gitRepoPath ?? "",
        };
      }
    }
  } catch {
    // fall through to fresh store
  }
  return fresh();
}

function persist(s: Store) {
  try {
    localStorage.setItem(KEY, JSON.stringify(s));
  } catch {
    // storage full: ignore
  }
}

export function loadMsgs(chatId: string): unknown[] {
  try {
    return JSON.parse(localStorage.getItem(MSG_PREFIX + chatId) ?? "[]") as unknown[];
  } catch {
    return [];
  }
}

export function saveMsgs(chatId: string, msgs: unknown) {
  try {
    localStorage.setItem(MSG_PREFIX + chatId, JSON.stringify(msgs));
  } catch {
    // storage full: ignore
  }
}

type StoreApi = {
  store: Store;
  setActiveChat: (chatId: string) => void;
  newChat: (projectId: string) => string;
  addProject: (name: string) => void;
  updateTitle: (chatId: string, title: string) => void;
  addBlock: (chatId: string, name: string) => void;
  setReportMeta: (chatId: string, meta: ReportMeta) => void;
  setChatVar: (chatId: string, v: ChatVar) => void;
  removeChatVar: (chatId: string, name: string) => void;
  setGitRepoPath: (p: string) => void;
  toggleGitChat: (chatId: string) => void;
  toggleBlockHidden: (chatId: string, name: string) => void;
  moveBlock: (chatId: string, index: number, dir: -1 | 1) => void;
  removeBlock: (chatId: string, name: string) => void;
};

const StoreContext = createContext<StoreApi | null>(null);

export function useStore(): StoreApi {
  const ctx = useContext(StoreContext);
  if (!ctx) throw new Error("useStore must be used inside StoreProvider");
  return ctx;
}

export function StoreProvider({ children }: { children: ReactNode }) {
  // load the persisted store only after mount: localStorage is browser-only,
  // reading it during the first client render would break SSR hydration
  const [store, setStore] = useState<Store | null>(null);

  useEffect(() => {
    setStore(loadStore());
  }, []);

  const update = useCallback((fn: (s: Store) => Store) => {
    setStore((prev) => {
      if (!prev) return prev;
      const next = fn(prev);
      persist(next);
      return next;
    });
  }, []);

  const setActiveChat = useCallback(
    (chatId: string) => update((s) => ({ ...s, activeChatId: chatId })),
    [update],
  );

  const newChat = useCallback(
    (projectId: string) => {
      const id = crypto.randomUUID();
      update((s) => ({
        ...s,
        chats: [
          ...s.chats,
          { id, title: "New chat", projectId, createdAt: Date.now() },
        ],
        activeChatId: id,
      }));
      return id;
    },
    [update],
  );

  const addProject = useCallback(
    (name: string) =>
      update((s) => ({
        ...s,
        projects: [...s.projects, { id: "p-" + crypto.randomUUID().slice(0, 8), name }],
      })),
    [update],
  );

  const updateTitle = useCallback(
    (chatId: string, title: string) =>
      update((s) => ({
        ...s,
        chats: s.chats.map((c) => (c.id === chatId ? { ...c, title } : c)),
      })),
    [update],
  );

  const addBlock = useCallback(
    (chatId: string, name: string) =>
      update((s) => {
        const blocks = s.blockOrder[chatId] ?? [];
        if (blocks.includes(name)) return s;
        return { ...s, blockOrder: { ...s.blockOrder, [chatId]: [...blocks, name] } };
      }),
    [update],
  );

  const moveBlock = useCallback(
    (chatId: string, index: number, dir: -1 | 1) =>
      update((s) => {
        const blocks = [...(s.blockOrder[chatId] ?? [])];
        const j = index + dir;
        if (j < 0 || j >= blocks.length) return s;
        [blocks[index], blocks[j]] = [blocks[j], blocks[index]];
        return { ...s, blockOrder: { ...s.blockOrder, [chatId]: blocks } };
      }),
    [update],
  );

  const removeBlock = useCallback(
    (chatId: string, name: string) =>
      update((s) => ({
        ...s,
        blockOrder: {
          ...s.blockOrder,
          [chatId]: (s.blockOrder[chatId] ?? []).filter((b) => b !== name),
        },
      })),
    [update],
  );

  const setReportMeta = useCallback(
    (chatId: string, meta: ReportMeta) =>
      update((s) => ({
        ...s,
        reportMeta: { ...s.reportMeta, [chatId]: meta },
      })),
    [update],
  );

  const setChatVar = useCallback(
    (chatId: string, v: ChatVar) =>
      update((s) => {
        const vars = [...(s.chatVars[chatId] ?? [])];
        const i = vars.findIndex((x) => x.name === v.name);
        if (i >= 0) vars[i] = v;
        else vars.push(v);
        return { ...s, chatVars: { ...s.chatVars, [chatId]: vars } };
      }),
    [update],
  );

  const removeChatVar = useCallback(
    (chatId: string, name: string) =>
      update((s) => ({
        ...s,
        chatVars: {
          ...s.chatVars,
          [chatId]: (s.chatVars[chatId] ?? []).filter((v) => v.name !== name),
        },
      })),
    [update],
  );

  const setGitRepoPath = useCallback(
    (p: string) => update((s) => ({ ...s, gitRepoPath: p })),
    [update],
  );

  const toggleGitChat = useCallback(
    (chatId: string) =>
      update((s) => ({
        ...s,
        gitChats: s.gitChats.includes(chatId)
          ? s.gitChats.filter((c) => c !== chatId)
          : [...s.gitChats, chatId],
      })),
    [update],
  );

  const toggleBlockHidden = useCallback(
    (chatId: string, name: string) =>
      update((s) => {
        const hidden = [...(s.hiddenBlocks[chatId] ?? [])];
        const i = hidden.indexOf(name);
        if (i >= 0) hidden.splice(i, 1);
        else hidden.push(name);
        return { ...s, hiddenBlocks: { ...s.hiddenBlocks, [chatId]: hidden } };
      }),
    [update],
  );

  // the persisted store is not loaded yet (first SSR/hydration render):
  // render nothing on the server, the client fills it right after mount
  if (!store) return null;

  return (
    <StoreContext.Provider
      value={{ store, setActiveChat, newChat, addProject, updateTitle, addBlock, moveBlock, removeBlock, setReportMeta, setChatVar, removeChatVar, setGitRepoPath, toggleGitChat, toggleBlockHidden }}
    >
      {children}
    </StoreContext.Provider>
  );
}
