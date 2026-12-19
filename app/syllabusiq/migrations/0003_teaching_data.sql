-- Teaching data: what the owner has chosen to keep from tutor conversations, in three separate layers.
--   1. conversations / messages (0002): the raw record. Never used for training as it is.
--   2. teaching_candidates: answers the owner nominated. Nothing here is trusted.
--   3. teaching_examples: only what the owner read and approved. Only these can be exported.
-- Passages are stored once, by hash, and only for answers that were nominated. They go when their book goes.
CREATE TABLE snippets (
  hash TEXT PRIMARY KEY, file_id TEXT NOT NULL REFERENCES files(id) ON DELETE CASCADE, page INTEGER NOT NULL, text TEXT NOT NULL);
CREATE INDEX snippets_file ON snippets(file_id);

CREATE TABLE teaching_candidates (
  id INTEGER PRIMARY KEY, message_id INTEGER UNIQUE REFERENCES messages(id) ON DELETE SET NULL,
  kind TEXT NOT NULL CHECK (kind IN ('explanation','maths','socratic','hint','code','correction')),
  status TEXT NOT NULL DEFAULT 'candidate' CHECK (status IN ('candidate','rejected')),
  frame TEXT NOT NULL,          -- JSON: system, user (with <<BOOK>>), history, sources [{n, hash, page, file_id, book, place}]
  answer TEXT NOT NULL, model TEXT NOT NULL DEFAULT '', signals TEXT NOT NULL DEFAULT '{}',   -- signals: rating, automatic checks
  note TEXT NOT NULL DEFAULT '', at TEXT NOT NULL, decided_at TEXT);

CREATE TABLE teaching_examples (
  id INTEGER PRIMARY KEY, candidate_id INTEGER,
  kind TEXT NOT NULL CHECK (kind IN ('explanation','maths','socratic','hint','code','correction')),
  frame TEXT NOT NULL, answer TEXT NOT NULL,
  edited INTEGER NOT NULL DEFAULT 0,        -- the owner rewrote the answer, so it is the owner's teaching, not the model's
  split TEXT NOT NULL CHECK (split IN ('train','heldout')),
  prompt_version TEXT NOT NULL, content_hash TEXT NOT NULL UNIQUE, note TEXT NOT NULL DEFAULT '', approved_at TEXT NOT NULL);
