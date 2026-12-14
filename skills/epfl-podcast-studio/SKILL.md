---
name: |
  epfl-podcast-studio
description: |
  Load this skill when the user works on the EPFL course heritage podcast project: turning course videos (Mediaspace), slides and lecture notes into original interview-style videocasts (audio + slides), building the slide-to-editable-elements method, or running the pilot feasibility study on one course.
---

# EPFL Podcast Studio

Systematic development of the podcasts presenting the user's EPFL teaching heritage. Project anchor: Personal Knowledge topic "Projets personnels" and the Org journal entry (topic 03 Publishing & Digital Tools, status ANALYSE, 2026-12-01).

## Concept

- Output: original interview podcasts, NOT raw lecture recordings. An interviewer element asks questions; the user's answers (cloned voice, optional cloned avatar/persona) summarize and discuss specific problems tied to his expertise.
- **Interviewer persona (decided 2026-12-03)**: the interviewer is a STUDENT interviewing the PROFESSOR (the user). Questions are asked from a student's point of view: genuine curiosity, sometimes naive or challenging, using the vocabulary of a motivated student ("Pourquoi c'est important ?", "Comment ça marche concrètement ?", "Quelle erreur classique font les étudiants ?"). The professor answers in his own voice, as in a course or office-hour discussion. Tone: sympathetic, pedagogical dialogue, never a journalistic or expert-to-expert interview. The student's questions must be PERTINENT and ENGAGING: they follow the flow of the professor's answers (react to what was just said, dig deeper, ask the natural follow-up), show that the student listens and understands, and drive the conversation forward rather than reading a static question list.
- Format: videocast. Audio interview supported by the user's actual slides shown on screen, structured as a list of question-answer pairs.
- Inputs: course directories from Moodle, EPFL Mediaspace, and the local computer.
- Companion method: transform slides into editable elements (figures, equations, text blocks + metadata) that can be reassembled into presentations manually or automatically by the podcast pipeline.

## Mandatory rule: reproducibility

Every programmatic action in this project must be performed as saved, versioned code, never as throwaway ad-hoc commands:

- All scripts live in the workspace GitHub repo (`FrancoisMarechal/workspace`), under a dedicated project folder (e.g. `epfl-podcast-studio/`), committed with clear messages.
- Each pipeline step is a named script (Python preferred) with CLI entry point, docstrings, and a small test or example invocation; document usage in a README in the same folder.
- Interactive exploration is allowed, but anything that produces project artifacts (transcripts, extracted slide elements, episode audio/video) must be re-runnable end-to-end from the repo.
- Record parameter choices and prompts (e.g. interview scripts, voice cloning settings) as versioned config files, not chat-only history.

## Pipeline stages (develop stage by stage, pilot first)

1. **Ingest**: collect course files from Moodle / Mediaspace / local; download videos and slides; keep a manifest with provenance.
2. **Transcribe**: extract audio, transcribe (e.g. Whisper), segment by lecture and topic.
3. **Slide decomposition**: convert slides to editable elements (extract figures, equations, text; attach metadata: course, lecture, slide number, caption) in a stable format (JSON index + assets).
4. **Interview synthesis**: generate the question-answer list from transcripts + notes + slides; interviewer questions synthesized separately from the user's answers; keep scripts in config files.
   - Persona rule: the questions are generated with the STUDENT persona (pertinent, engaged, listening): each question builds on the professor's previous answer, digs deeper or opens the natural next topic; the answers are the PROFESSOR's (the user's) explanations, faithful to what he actually said in the course.
   - Question generation prompt (versioned config, e.g. `interviewer.yaml`): for each topic/segment, produce 1-3 student questions of types: motivation ("pourquoi s'en soucier ?"), understanding ("pouvez-vous expliquer X plus simplement ?"), example/application ("avez-vous un exemple concret ?"), and exam-level check ("qu'est-ce qu'il faut retenir ?").
   - Answer generation: grounded in the transcript and notes; keep the professor's actual phrasings and examples; never invent technical content not present in the sources.
   - Output format: JSON list of `{question, answer, slide_refs, segment_ref}` pairs, reviewable and editable by the user before synthesis.
5. **Voice/avatar**: clone the user's voice from lecture audio (explicit user consent, his own voice); generate interviewer voice with a distinct synthetic voice; optional video avatar.
6. **Assembly**: render the videocast (answer voice + slide visuals synced to the Q&A), e.g. via ffmpeg; produce episode + show notes.
7. **Publication**: episode library, metadata, hosting decision to be made at that stage.

## Working rules

- Stage-by-stage: each session advances one stage of one step; keep the Org journal entry checkboxes in sync (topic 03, entry 2026-12-01) and update Personal Knowledge when decisions are made.
- Feasibility first: everything starts with the pilot on one chosen course/presentation; do not generalize before the pilot episode validates the concept.
- Desktop required for local file access, Mediaspace downloads and heavy rendering; queue work otherwise.
- Ethical/consent: only the user's own materials and voice; cloned voice used only for his own answers.
