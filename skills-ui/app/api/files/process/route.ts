import { spawn } from "node:child_process";
import { writeFileSync } from "node:fs";
import path from "node:path";
import os from "node:os";

/**
 * POST { name, mime, data (base64) } → readable text of the attached file.
 * - PDF: text extracted with pypdf (python3), falling back to pdftotext.
 * - Image: transcribed/described by the Mistral vision model.
 * Used by the chat upload button so PDFs and images become processable text.
 */
export async function POST(req: Request) {
  try {
    const { name, mime, data } = (await req.json()) as {
      name?: string;
      mime?: string;
      data?: string;
    };
    if (!name || typeof data !== "string") {
      return Response.json({ ok: false, error: "name and data are required" }, { status: 400 });
    }

    const buf = Buffer.from(data, "base64");

    if (mime === "application/pdf" || /\.pdf$/i.test(name)) {
      // write to a temp file for the extractors
      const tmp = path.join(os.tmpdir(), `skills-ui-${Date.now()}.pdf`);
      writeFileSync(tmp, buf);

      const runCmd = (cmd: string, args: string[]) =>
        new Promise<{ code: number | null; out: string }>((resolve) => {
          const p = spawn(cmd, args, { cwd: os.tmpdir() });
          let out = "";
          p.stdout.on("data", (d) => (out += d.toString()));
          p.stderr.on("data", (d) => (out += d.toString()));
          const t = setTimeout(() => {
            p.kill("SIGKILL");
            resolve({ code: null, out: "" });
          }, 60_000);
          p.on("error", () => {
            clearTimeout(t);
            resolve({ code: null, out: "" });
          });
          p.on("close", (code) => {
            clearTimeout(t);
            resolve({ code, out });
          });
        });

      // 1) pypdf via python3
      const py = await runCmd("python3", [
        "-c",
        `from pypdf import PdfReader
r = PdfReader(${JSON.stringify(tmp)})
print("\\n\\n".join((p.extract_text() or "") for p in r.pages))`,
      ]);
      if (py.code === 0 && py.out.trim()) {
        return Response.json({ ok: true, kind: "pdf-text", text: py.out.slice(0, 200_000) });
      }
      // 2) pdftotext (poppler)
      const pd = await runCmd("pdftotext", [tmp, "-"]);
      if (pd.code === 0 && pd.out.trim()) {
        return Response.json({ ok: true, kind: "pdf-text", text: pd.out.slice(0, 200_000) });
      }
      // 3) Mistral OCR API (no local install needed)
      let ocrError = "";
      try {
        const ocrRes = await fetch("https://api.mistral.ai/v1/ocr", {
          method: "POST",
          headers: {
            "content-type": "application/json",
            authorization: `Bearer ${process.env.MISTRAL_API_KEY ?? ""}`,
          },
          body: JSON.stringify({
            model: "mistral-ocr-latest",
            document: {
              type: "document_url",
              document_url: `data:application/pdf;base64,${data}`,
            },
          }),
        });
        const ocrRaw = await ocrRes.text();
        if (ocrRes.ok) {
          const ocr = JSON.parse(ocrRaw) as {
            pages?: { markdown?: string }[];
          };
          const text = (ocr.pages ?? [])
            .map((p) => p.markdown ?? "")
            .join("\n\n---\n\n")
            .trim();
          if (text) {
            return Response.json({
              ok: true,
              kind: "pdf-text (mistral-ocr)",
              text: text.slice(0, 200_000),
            });
          }
          ocrError = "OCR returned no text (image-based PDF with no OCR result)";
        } else {
          ocrError = `mistral-ocr HTTP ${ocrRes.status}: ${ocrRaw.slice(0, 300)}`;
        }
      } catch (e) {
        ocrError = `mistral-ocr call failed: ${String(e)}`;
      }
      return Response.json({
        ok: false,
        error: `PDF text extraction failed (pypdf and pdftotext not installed; ${ocrError}). Install one of: pip3 install pypdf  (or brew install poppler).`,
      });
    }

    if (mime?.startsWith("image/")) {
      // vision transcription via the Mistral API
      const res = await fetch("https://api.mistral.ai/v1/chat/completions", {
        method: "POST",
        headers: {
          "content-type": "application/json",
          authorization: `Bearer ${process.env.MISTRAL_API_KEY ?? ""}`,
        },
        body: JSON.stringify({
          model: "mistral-large-latest",
          messages: [
            {
              role: "user",
              content: [
                {
                  type: "text",
                  text: "Transcribe ALL text visible in this image (tables, labels, captions, numbers), then add a short structured description of the figure/document. Output only the transcription and description.",
                },
                {
                  type: "image_url",
                  image_url: `data:${mime};base64,${data}`,
                },
              ],
            },
          ],
          max_tokens: 4000,
        }),
      });
      const json = (await res.json()) as {
        choices?: { message?: { content?: string } }[];
        error?: { message?: string };
      };
      const text = json.choices?.[0]?.message?.content;
      if (!text) {
        return Response.json({
          ok: false,
          error: `vision transcription failed: ${json.error?.message ?? `HTTP ${res.status}`}`,
        });
      }
      return Response.json({ ok: true, kind: "image-description", text });
    }

    return Response.json({
      ok: false,
      error: `no processor for ${mime ?? "unknown"} files`,
    });
  } catch (e) {
    console.error("[api/files/process] POST failed:", e);
    return Response.json({ ok: false, error: String(e) }, { status: 500 });
  }
}
