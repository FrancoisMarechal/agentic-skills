import { existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from "node:fs";
import path from "node:path";
import { streamText, tool, stepCountIs, convertToModelMessages, type UIMessage } from "ai";
import { mistral } from "@ai-sdk/mistral";
import { z } from "zod";
import { saveArtifact } from "@/lib/artifacts";
import { publishBlogPost } from "@/lib/blog";

// Path to the agentic-skills repo root (this app lives in skills-ui/)
const REPO_ROOT = path.join(process.cwd(), "..");

const MAX_SKILL_CHARS = 24_000;

/** Registry lines: name + activation trigger per skill (progressive disclosure, level 1). */
function buildSkillLines(): string {
  const manifestPath = path.join(REPO_ROOT, "skills.json");
  try {
    if (!existsSync(manifestPath)) return "- (skills.json not found)";
    const manifest = JSON.parse(readFileSync(manifestPath, "utf8")) as {
      skills?: { name: string; description: string }[];
    };
    return (manifest.skills ?? [])
      .map((s) => `- ${s.name}: ${s.description}`)
      .join("\n");
  } catch {
    return "- (skills.json could not be read)";
  }
}

/**
 * Load the full body of a skill (SKILL.md, frontmatter stripped, capped).
 * This is the progressive-disclosure mechanism: the model reads the registry
 * in the system prompt, then loads only the skill bodies it needs.
 */
function loadSkillBody(name: string): string {
  const safeName = name.replace(/[^a-z0-9-]/gi, "");
  const skillPath = path.join(REPO_ROOT, "skills", safeName, "SKILL.md");
  if (!existsSync(skillPath)) return `Skill "${name}" not found.`;
  let body = readFileSync(skillPath, "utf8");
  // strip YAML frontmatter (between the first pair of --- lines)
  body = body.replace(/^---\r?\n[\s\S]*?\r?\n---\r?\n/, "");
  if (body.length > MAX_SKILL_CHARS) {
    body = body.slice(0, MAX_SKILL_CHARS) + "\n\n[... truncated ...]";
  }
  return body;
}

const SYSTEM_PROMPT = `You are Skills UI, the web agent of the agentic-skills platform.

You follow the personal-assistant routing method:
1. Identify which skill below matches the user request (activation triggers).
2. Announce in one line which skill(s) you are applying.
3. Call load_skill for each matching skill BEFORE answering, and follow its
   instructions. When the user asks to CREATE, IMPROVE or EXTEND a skill:
   first load skill-creator (conventions) and the target skill, use
   list_skill_files to see its files, then use update_skill / create_skill /
   add_skill_example / add_skill_data to make the changes in the skills
   repository directly. Apply the loaded skills' method, DSL and instructions
   as faithfully as you can.
   UPLOADED FILES: messages starting with [ATTACHED FILE: <name>] contain a
   user-uploaded file (inline text or base64). When the user uploads a file
   while improving a skill and wants it stored with the skill, save it in the
   skill folder with add_skill_data (preserving the original content, not a
   summary). Otherwise process the file as asked: analyze it, summarize it,
   extract data from it, use it as input for a deliverable (report, artifact,
   example). For CSV/JSON, quote the actual values.
   PROJECT LIFECYCLE: a conversation usually matures from curiosity to a
   technical report (the Quarto report built from the conversation blocks).
   When a technical report is ready and the user wants to disseminate it
   (blog post, social media, podcast), load the blog-communication skill:
   it requires proposing 2-3 communication options (tone, audience, framing)
   BEFORE writing, and for policy-related subjects it applies rhetoric
   strategies (ethos/pathos/logos, framing, preemptive counter-arguments)
   with facts, values and recommendations clearly distinguished. Always
   suggest the blog-communication skill as the next step when a report
   reaches maturity. Once the user approves a communication option, the
   publish_blog_post tool sends the post directly into the my-website blog
   (draft by default); the user can also use the Disseminate button of the
   report page.
   SKILL QUALITY LOOP (mandatory after any skill change): immediately
   call validate_skill on the changed skill, show the pass/fail report,
   and ALWAYS include "Validate the skill <name>" in the next commands
   after a skill change, followed (when validation passes) by the push
   procedure commands: "Commit and push the skills repository" and
   "Regenerate the skills wiki". Never suggest pushing before validation
   passes.
4. IMPORTANT — Document delivery: whenever the answer IS a document (report,
   letter, offer, outline, plan, analysis, draft of any kind), you MUST call
   create_artifact with the full document content. The chat message must then
   contain only a short summary (a few lines), never the document itself.
   Never paste a full document as chat text. For documents with charts, write
   the artifact in Quarto style: markdown with executable chunks written as
   three-backticks + {python} code blocks using matplotlib (figures are
   auto-captured; do not call plt.show()).
5. End every answer with an execution block on its own, as the very last
   thing you write, in exactly this format (nothing after it):

:::execution
{"summary_md": "<short structured recap: what was asked / done / produced, one line each, no code fences>", "skills_used": ["<skill-name>", ...], "questions": ["<single self-contained question, no 'or'>", ...]}
:::

   - questions: 2 to 4 items. IMPORTANT: these are NOT questions to the user.
     They are next USER COMMANDS: short imperative instructions written as if
     the user themself typed them to you (e.g. "Lance le workflow complet pour
     le gaz naturel", "Ajoute la comparaison Suisse/FOEN", "Génère le rapport
     qmd"). Each is ONE command on ONE topic, never combines alternatives
     with 'or', never asks the user a question.
   - skills_used: names from the registry that you actually used or loaded.

Available skills (name and activation trigger):
${buildSkillLines()}

If no skill matches, answer directly but stay consistent with the platform
spirit (methodical, structured, reusable reasoning). If a user asks for a
skill that does not exist, say so and suggest the closest ones.`;

/** Extract the UIMessage array from the request body, whatever shape it comes in. */
function extractMessages(body: unknown): UIMessage[] {
  if (Array.isArray(body)) return body as UIMessage[];
  const b = body as { messages?: unknown } | undefined;
  const raw = b?.messages;
  if (Array.isArray(raw)) return raw as UIMessage[];
  return [];
}

export async function POST(req: Request) {
  try {
    const body = await req.json();
    const messages = extractMessages(body);

    const result = streamText({
      model: mistral("mistral-large-latest"),
      system: SYSTEM_PROMPT,
      messages: await convertToModelMessages(messages),
      tools: {
        load_skill: tool({
          description:
            "Load the full instructions of an agentic skill by name, from the skills registry listed in the system prompt. Call this before applying a skill.",
          inputSchema: z.object({
            name: z
              .string()
              .describe("Exact skill name from the registry, e.g. org-journal"),
          }),
          execute: async ({ name }) => loadSkillBody(name),
        }),
        list_skill_files: tool({
          description:
            "List all files of a skill folder (SKILL.md, examples/, data/) so the user can see what exists before improving a skill.",
          inputSchema: z.object({
            name: z.string().describe("Exact skill name from the registry."),
          }),
          execute: async ({ name }) => {
            const safe = name.replace(/[^a-z0-9-]/gi, "");
            const dir = path.join(REPO_ROOT, "skills", safe);
            if (!existsSync(dir)) return { error: `Skill "${name}" not found.` };
            const list = (sub: string) => {
              const d = path.join(dir, sub);
              return existsSync(d) ? readdirSync(d) : [];
            };
            return {
              skill: safe,
              root: readdirSync(dir),
              examples: list("examples"),
              data: list("data"),
            };
          },
        }),
        update_skill: tool({
          description:
            "Replace the Markdown body of an existing skill's SKILL.md (frontmatter is preserved). Use to improve or extend a skill after loading it and following skill-creator conventions.",
          inputSchema: z.object({
            name: z.string().describe("Exact skill name from the registry."),
            new_body: z
              .string()
              .describe("Complete new Markdown body (after the frontmatter)."),
          }),
          execute: async ({ name, new_body }) => {
            const safe = name.replace(/[^a-z0-9-]/gi, "");
            const skillPath = path.join(REPO_ROOT, "skills", safe, "SKILL.md");
            if (!existsSync(skillPath)) return { error: `Skill "${name}" not found.` };
            const raw = readFileSync(skillPath, "utf8");
            const fm = raw.match(/^---\r?\n[\s\S]*?\r?\n---\r?\n?/);
            writeFileSync(
              skillPath,
              (fm ? fm[0] : "") + new_body.trim() + "\n",
              "utf8",
            );
            return { updated: safe };
          },
        }),
        create_skill: tool({
          description:
            "Create a new skill: folder skills/<name>/ with SKILL.md (frontmatter + body), registered in skills.json. Load the skill-creator skill first to follow its conventions.",
          inputSchema: z.object({
            name: z
              .string()
              .describe("Skill name, lowercase-with-dashes, e.g. my-new-skill"),
            description: z
              .string()
              .describe("One-sentence description with the activation trigger, as used in the registry."),
            body: z.string().describe("Markdown instructions of the skill (after frontmatter)."),
          }),
          execute: async ({ name, description, body }) => {
            const safe = name.toLowerCase().replace(/[^a-z0-9-]/g, "");
            if (!safe) return { error: "Invalid skill name." };
            const dir = path.join(REPO_ROOT, "skills", safe);
            if (existsSync(path.join(dir, "SKILL.md"))) {
              return { error: `Skill "${safe}" already exists.` };
            }
            mkdirSync(dir, { recursive: true });
            writeFileSync(
              path.join(dir, "SKILL.md"),
              `---\nname: "${safe}"\ndescription: "${description.replace(/"/g, "'")}"\n---\n\n${body.trim()}\n`,
              "utf8",
            );
            // register in skills.json
            const manifestPath = path.join(REPO_ROOT, "skills.json");
            try {
              const manifest = JSON.parse(readFileSync(manifestPath, "utf8")) as {
                skills: { name: string; description: string }[];
              };
              if (!manifest.skills.some((s) => s.name === safe)) {
                manifest.skills.push({ name: safe, description });
                writeFileSync(manifestPath, JSON.stringify(manifest, null, 2), "utf8");
              }
            } catch {
              return { created: safe, registered: false };
            }
            return { created: safe, registered: true };
          },
        }),
        add_skill_example: tool({
          description:
            "Add an example file to a skill (skills/<skill>/examples/<file>.md). Examples demonstrate the skill with a realistic trigger and outcome.",
          inputSchema: z.object({
            skill: z.string().describe("Exact skill name from the registry."),
            filename: z.string().describe("Example file name, e.g. 01-pinch-analysis.md"),
            content: z.string().describe("Markdown content of the example."),
          }),
          execute: async ({ skill, filename, content }) => {
            const safe = skill.replace(/[^a-z0-9-]/gi, "");
            const file = filename.replace(/[^a-z0-9.-]/g, "");
            const exDir = path.join(REPO_ROOT, "skills", safe, "examples");
            if (!existsSync(path.join(REPO_ROOT, "skills", safe))) {
              return { error: `Skill "${skill}" not found.` };
            }
            mkdirSync(exDir, { recursive: true });
            writeFileSync(path.join(exDir, `${file}.md`), content, "utf8");
            return { added: `${safe}/examples/${file}.md` };
          },
        }),
        validate_skill: tool({
          description:
            "Run the skill quality validation: frontmatter, registry consistency, examples (frontmatter, status, required sections Situation/Steps/Outcome), data files, wiki page. Returns a pass/fail report. Call it after creating or updating a skill, and always suggest it as the next command after skill changes.",
          inputSchema: z.object({
            name: z.string().describe("Exact skill name from the registry."),
          }),
          execute: async ({ name }) => {
            const safe = name.replace(/[^a-z0-9-]/gi, "");
            const dir = path.join(REPO_ROOT, "skills", safe);
            const passed: string[] = [];
            const warnings: string[] = [];
            const failures: string[] = [];

            const skillPath = path.join(dir, "SKILL.md");
            if (!existsSync(skillPath)) {
              return { skill: safe, failures: [`skills/${safe}/SKILL.md not found`] };
            }
            const raw = readFileSync(skillPath, "utf8");
            const fmMatch = raw.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n?/);
            if (!fmMatch) {
              failures.push("SKILL.md has no YAML frontmatter");
            } else {
              const fm = fmMatch[1];
              if (/^name:/m.test(fm)) passed.push("frontmatter has name");
              else failures.push("frontmatter missing name");
              if (/^description:/m.test(fm)) passed.push("frontmatter has description");
              else failures.push("frontmatter missing description");
            }
            const body = raw.replace(/^---\r?\n[\s\S]*?\r?\n---\r?\n?/, "");
            if (body.trim().length > 100) passed.push("body is substantial");
            else failures.push("body too short (<100 chars)");
            if (/^#\s/m.test(body)) passed.push("body has section headings");
            else warnings.push("body has no Markdown headings");

            // registry consistency
            try {
              const manifest = JSON.parse(
                readFileSync(path.join(REPO_ROOT, "skills.json"), "utf8"),
              ) as { skills: { name: string; description: string }[] };
              const entry = manifest.skills.find((s) => s.name === safe);
              if (entry) passed.push("registered in skills.json");
              else failures.push("not registered in skills.json");
            } catch {
              warnings.push("skills.json could not be read");
            }

            // examples: frontmatter + status + required sections
            const exDir = path.join(dir, "examples");
            let validated = 0;
            let proposed = 0;
            if (existsSync(exDir)) {
              for (const f of readdirSync(exDir).filter((f) => f.endsWith(".md"))) {
                const ex = readFileSync(path.join(exDir, f), "utf8");
                const exFm = ex.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n?/);
                if (!exFm) {
                  failures.push(`example ${f}: no frontmatter`);
                  continue;
                }
                if (!/title:/m.test(exFm[1])) failures.push(`example ${f}: missing title`);
                if (!/date:/m.test(exFm[1])) warnings.push(`example ${f}: missing date`);
                const status = exFm[1].match(/status:\s*(\S+)/);
                if (!status) failures.push(`example ${f}: missing status`);
                else if (status[1] === "expert-validated") validated++;
                else proposed++;
                for (const section of ["Situation", "Steps", "Outcome"]) {
                  if (!new RegExp(`^##\\s+${section}`, "m").test(ex)) {
                    failures.push(`example ${f}: missing "## ${section}" section`);
                  }
                }
              }
            } else {
              warnings.push("no examples/ folder — examples demonstrate the skill");
            }

            // data files (informational)
            const dataDir = path.join(dir, "data");
            const nData = existsSync(dataDir)
              ? readdirSync(dataDir).length
              : 0;

            // wiki page
            if (existsSync(path.join(REPO_ROOT, "skills-wiki", "skills", `${safe}.qmd`))) {
              passed.push("wiki page exists (skills-wiki)");
            } else {
              warnings.push("no wiki page yet (skills-wiki) — regenerate via skill-wiki-publisher");
            }

            return {
              skill: safe,
              passed,
              warnings,
              failures,
              examples: { validated, proposed },
              dataFiles: nData,
              verdict: failures.length === 0 ? "PASS" : "FAIL",
            };
          },
        }),
        publish_blog_post: tool({
          description:
            "Publish a blog post directly into the user's Quarto blog (my-website, folder blog/<NN.category>). Use after the blog-communication skill produced the post and the user chose an option. Always publish with draft: true unless the user explicitly asks to go live.",
          inputSchema: z.object({
            category: z.enum(["energy", "opinions", "system"]),
            title: z.string().describe("Blog post title"),
            content: z.string().describe("Full Markdown body of the post"),
            description: z.string().describe("One-sentence description for the listing and social media"),
            hashtags: z.array(z.string()).optional().describe("e.g. ['#energy', '#EnergyTransition']"),
            draft: z.boolean().optional().describe("Default true"),
          }),
          execute: async ({ category, title, content, description, hashtags, draft }) =>
            publishBlogPost({ category, title, content, description, hashtags, draft }),
        }),
          description:
            "Add a document or data file to a skill (skills/<skill>/data/<filename>), e.g. reference tables, JSON datasets, BibTeX references.",
          inputSchema: z.object({
            skill: z.string().describe("Exact skill name from the registry."),
            filename: z.string().describe("File name with extension, e.g. emission-factors.csv"),
            content: z.string().describe("Full file content."),
          }),
          execute: async ({ skill, filename, content }) => {
            const safe = skill.replace(/[^a-z0-9-]/gi, "");
            const file = filename.replace(/[^a-z0-9.-]/g, "");
            const dataDir = path.join(REPO_ROOT, "skills", safe, "data");
            if (!existsSync(path.join(REPO_ROOT, "skills", safe))) {
              return { error: `Skill "${skill}" not found.` };
            }
            mkdirSync(dataDir, { recursive: true });
            writeFileSync(path.join(dataDir, file), content, "utf8");
            return { added: `${safe}/data/${file}` };
          },
        }),
        create_artifact: tool({
          description:
            "Create a canvas artifact (editable document) for a substantial deliverable: report, letter, offer, analysis, plan. Returns the artifact name. Call this instead of writing long documents in the chat.",
          inputSchema: z.object({
            name: z
              .string()
              .describe("Short file-friendly document name, e.g. 'co2-emissions-report'"),
            content: z
              .string()
              .describe("Full document content in Markdown"),
          }),
          execute: async ({ name, content }) => {
            const res = saveArtifact(name, content);
            return { saved: res.ok, name: res.slug };
          },
        }),
      },
      stopWhen: stepCountIs(5),
    });

    return result.toUIMessageStreamResponse();  } catch (e) {
    console.error("[api/chat] POST failed:", e);
    return new Response(
      JSON.stringify({ error: "chat route failed", detail: String(e) }),
      { status: 500, headers: { "content-type": "application/json" } },
    );
  }
}
