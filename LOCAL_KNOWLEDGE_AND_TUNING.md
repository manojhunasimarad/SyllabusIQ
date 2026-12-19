# Local textbook knowledge and tutor improvement

Added 2026-12-19, for version 0.3.0. This describes what the app does now, what is designed but not built, and what needs
hardware or a decision. It does not delay or change the textbook tutor, which works without any of it.

**Principle.** Books are *knowledge*: kept in search, cited, added and removed freely. Tuning, if it is ever justified, is
only for *teaching behaviour*: how to explain, hint, ask, cite and say "these pages do not say". A model is never trained to
remember a book.

## 1. Status

| Capability | State |
|---|---|
| Several PDF books, page-level search with printed page labels, section list from the PDF outline | **Built and tested** (417-page book: 28/50 first hit in the right section, 41 in the top 3, 46 in the top 10) |
| Provenance: every passage carries book, file hash, page and printed page; citations are checked by code | **Built and tested** |
| Add/remove books without retraining; text is derived, not stored twice (backups leave page text out) | **Built and tested** |
| Opt-in capture of tutor answers, owner review, approved examples, held-out split, local export | **Built and tested** (this version) |
| Recurring mistakes, helpful/confusing ratings | **Built** (reported in Settings; data came from existing marks and ratings) |
| Base-vs-tuned comparison with blind A/B and a rule-based recommendation | **Built and tested with a stand-in model.** Not yet run on a real tuned model, because none exists |
| Fine-tuning itself | **Not built, deliberately.** See section 4: the data does not exist yet |
| Equation-level pieces, embeddings, lecture notes / code / notebook files, scanned-book OCR | **Designed, not built** (section 2) |

## 2. Local textbook knowledge base

```
PDF file (SHA-256 id) --worker process--> pages (text, quality) --> pieces (~900 chars, page-bound) --> FTS5 index
                                              |                                     |
                                    sections from outline                  [planned] embeddings, equation pieces
```

* **Levels.** Book > section (PDF outline) > page > piece (a paragraph-sized window). Retrieval returns pieces, always
  with file, page and printed place. Chapter and section come from the outline when the PDF has one.
* **Equations.** Text extraction garbles many formulas (9 of 417 pages came out garbled). Today a formula is found by the
  words around it, and the reader can send a picture of a selection to the vision model. *Planned:* detect math-heavy
  lines, store them as their own `equation` pieces with the page, and keep the picture crop as the source of truth.
* **No duplication.** Page text and pieces are derived from the PDF and are re-created after a restore. Passages used in
  teaching examples are stored once, by hash, only for answers you offered, and go when their book goes.
* **Other material.** Lecture notes and code files are not indexed yet. Plan: add a reader per format (Markdown, text,
  notebooks, source files) that produces the same `pages`/`pieces`, so retrieval, citation and removal work unchanged.
* **Retrieval upgrade.** Keyword search misses about half of first hits on the real book. The M0 work measured a local
  embedding model. Plan: hybrid ranking (keyword + embedding) behind the same `search()`, measured with
  `tools/check_retrieval.py` before and after. Embeddings would be derived data in a separate table.

## 3. Learning from your interactions

```
raw record            conversations, messages, ratings, difficulties, marks   (always local; the app's own memory)
   | you press "Offer as a teaching example" (needs the switch in Settings)
candidate             untrusted copy of one answer + how it was asked + its passages by hash
   | you read it, may rewrite it, tick "I have read all of it and it is correct"; automatic checks must still pass
approved example      the only layer that can be exported; deterministic train / held-out split by book page
   | Export
training/<time>/      train.jsonl, heldout.jsonl, MANIFEST.json (+ README, .gitignore) inside the data folder
```

* Off by default. Nothing is captured for training unless you switch it on and press the button per answer.
* **No AI answer becomes an example by itself.** Approval is refused when the answer cites a source that does not exist,
  quotes words not on its pages, names a page it was not shown, states the result in a hint, claims to have run code, or was
  rated "wrong" and left unedited. A rewritten answer is stored as *your* teaching (`edited`).
* Held-out split is by book and page, so neighbouring questions never sit on both sides.
* **Which explanations helped or confused** comes from the three ratings ("Clear now", "Still unclear", "It's wrong").
  **Recurring mistakes** come from your marked attempts (gap or misreading twice or more on one concept).
* Raw conversations are never exported. "Forget all of this" removes candidates, examples and stored passages, not conversations.

## 4. Does fine-tuning make sense? Research summary

**What the sources say** (checked 2026-12-19; hardware figures are the vendors' own and move quickly):
* Unsloth lists 16-bit LoRA memory for Qwen3.5 as about 3 GB (0.8B), 5 GB (2B), 10 GB (4B), 22 GB (9B), and says its 4-bit
  QLoRA is the lowest-memory option for consumer GPUs. One third-party guide says Unsloth recommends 16-bit LoRA over
  4-bit for the Qwen3.5 family. *Verify before relying on 4-bit.*
* Ollama imports a LoRA adapter with `ADAPTER` in a Modelfile, only on the **same base**, and recommends non-quantized
  adapters. Its documented safetensors-adapter list names Llama, Mistral and Gemma, not Qwen3.5; the other route is a GGUF
  adapter (llama.cpp's converter) or a merged GGUF model. *Whether this works for Qwen3.5 is unverified: test on a tiny run first.*
* Published small-model tutoring work (a synthetic tutoring-dialogue set, a DPO-tuned Socratic model, a debugging tutor
  tuned on about 8,000 tutor turns, a QLoRA Socratic chatbot) reports gains in Socratic behaviour. All used **thousands**
  of examples, mostly generated by larger models and checked by teachers. None is a one-student, hundreds-of-examples setting.

**What this means here**

| Hardware | Verdict |
|---|---|
| This laptop (GTX 1650, 4 GB, no bf16) | Cannot train the 2B or 4B (the 2B alone needs ~5 GB in 16-bit). Fine for: capture, export, evaluation, and at most a tiny pipeline test on a sub-1B model. It would not improve the tutor. |
| V100 32 GB | Enough for LoRA on the 2B (~5 GB), 4B (~10 GB) and even 9B (~22 GB). Volta has no bf16, so train in fp16 and watch stability. *Access and tool support unverified.* |

| Idea | Worth trying? | Why |
|---|---|---|
| Teach book facts into the model | **No** | RAG already gives citations and removal; training would memorise passages and cannot forget a removed book |
| Socratic / hint style | **Yes, first** | A style the 2B follows inconsistently; judged by code (question, no result) |
| Citation and "these pages do not say" behaviour | **Yes** | Small model drifts; checked by code |
| Maths explanation | **Maybe** | Risk of teaching confident wrong steps. Only with owner-corrected examples; judged against reference numbers plus review |
| Programming debugging | **Maybe** | The prompt change ("follow the code by hand") already fixed the bug-finding case. Tune only if it still fails |
| Training on the 2B's own approved answers | **Weak** | It can only learn to repeat itself. The value is in answers you *rewrote* |

**Decision gate (all must hold).** (1) at least 300 approved train examples, including 80 hint/Socratic and 80 maths,
and at least 30 held out; (2) after prompt and code fixes, the self-exam and held-out hint/citation rates still fall short;
(3) you decide where training runs (D-1 below). Until then the right work is better prompts, retrieval and data.

**If the gate is passed.** Supervised LoRA (rank ~16), loss on the answer only (never on the passages, so the model is not
trained to reproduce book text); then compare, then import as an extra model named `siq-tutor-…`. Preference pairs
(a rated "clear" answer vs a "wrong" one for the same question) are a natural next step after SFT.

**D-1 (yours, not needed yet).** Training data holds passages from your books and your conversations. Copying it to any
other machine, including a V100 in a lab or cloud, is leaving this laptop. Default: it does not leave. Decide only when
the gate is passed.

## 5. Evaluation before any tuned model is used

`python -m syllabusiq.modelcompare BASE TUNED --heldout heldout.jsonl` runs both models on the same held-out questions, plus
the self-exam, and writes `compare.json` and a blind `blind_review.json`.

| Measure | How |
|---|---|
| Textbook grounding, citation accuracy, hallucination rate | By code: nonexistent source numbers, quotations not on the pages, page numbers |
| Hint quality | By code: ends in a question, does not state the result |
| Mathematical correctness | Crude by code (numbers from your reference answer), then your review |
| Explanation quality | **You**, blind A/B (answers shuffled, key kept apart) |
| Programming assistance | By code (no claim of running code) and the self-exam's code tasks; your review |
| Latency, memory | First-word time, tokens a second, lowest free memory |

Recommendation: `keep_base` unless no automatic measure is worse, speed and memory are within limits (1.5x, +300 MB), and you
preferred the tuned answers in at least 60% of the blind comparisons. It only recommends; the app's model setting is yours.
The original model stays installed and selected; a tuned model is only one more name in the list.

## 6. Privacy and ownership

* Books, extracted text, conversations, examples, exports and any adapters stay on this laptop. No code path sends them
  anywhere; the only network traffic is to Ollama on 127.0.0.1. Cloud models are never offered.
* `data/` is ignored by Git, and `training/` carries its own ignore-everything file. Exports are separate from backups.
* Backups include the stored passages of offered answers (they are needed for examples to stay usable) but not page text.
* Your collection is private study material. Do not redistribute the books, the exported dataset or any adapter trained from
  them; an adapter is derived from that material. Each export folder says so in its manifest.
