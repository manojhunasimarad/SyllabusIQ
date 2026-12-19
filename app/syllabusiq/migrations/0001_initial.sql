-- First schema. Never edit this file after it has been used: add 0002_... instead.

CREATE TABLE settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);

-- Library. Nothing in these tables can change what has been shown (rule M-1).
CREATE TABLE subjects (
  id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE, goal_date TEXT,
  position INTEGER NOT NULL DEFAULT 0, created_at TEXT NOT NULL);
CREATE TABLE books (
  id INTEGER PRIMARY KEY, title TEXT NOT NULL, edition TEXT NOT NULL DEFAULT '',
  kind TEXT NOT NULL CHECK (kind IN ('book','notes','paper','other')), created_at TEXT NOT NULL);
CREATE TABLE shelves (
  book_id INTEGER NOT NULL REFERENCES books(id) ON DELETE CASCADE,
  subject_id INTEGER NOT NULL REFERENCES subjects(id) ON DELETE CASCADE,
  role TEXT NOT NULL DEFAULT 'primary' CHECK (role IN ('primary','supplementary')),
  PRIMARY KEY (book_id, subject_id));
CREATE TABLE files (
  id TEXT PRIMARY KEY,                       -- SHA-256 of the file
  book_id INTEGER NOT NULL REFERENCES books(id) ON DELETE CASCADE,
  original_name TEXT NOT NULL, bytes INTEGER NOT NULL, pages INTEGER,
  labels TEXT,                               -- JSON list of printed page labels, or null
  label_offset INTEGER,                      -- PDF page that is printed page 1, set by hand
  text_layer TEXT NOT NULL DEFAULT 'unknown', added_at TEXT NOT NULL);
CREATE TABLE sections (
  id INTEGER PRIMARY KEY, file_id TEXT NOT NULL REFERENCES files(id) ON DELETE CASCADE,
  position INTEGER NOT NULL, level INTEGER NOT NULL, title TEXT NOT NULL,
  first_page INTEGER NOT NULL, last_page INTEGER NOT NULL);
CREATE INDEX sections_file ON sections(file_id, position);

-- Learning engine.
CREATE TABLE concepts (
  id TEXT PRIMARY KEY, title TEXT NOT NULL, subject_id INTEGER REFERENCES subjects(id) ON DELETE SET NULL,
  origin TEXT NOT NULL CHECK (origin IN ('pack','own')),
  status TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active','parked')),
  position INTEGER NOT NULL DEFAULT 0, revision INTEGER NOT NULL DEFAULT 1,
  body TEXT NOT NULL DEFAULT '{}', created_at TEXT NOT NULL);
CREATE TABLE concept_names (
  concept_id TEXT NOT NULL REFERENCES concepts(id) ON DELETE CASCADE, name TEXT NOT NULL,
  PRIMARY KEY (concept_id, name));
CREATE TABLE concept_skills (
  concept_id TEXT NOT NULL REFERENCES concepts(id) ON DELETE CASCADE,
  skill TEXT NOT NULL CHECK (skill IN ('state','explain','compute','reason','use')),
  position INTEGER NOT NULL, PRIMARY KEY (concept_id, skill));
CREATE TABLE needs (
  concept_id TEXT NOT NULL REFERENCES concepts(id) ON DELETE CASCADE,
  needs_id TEXT NOT NULL REFERENCES concepts(id) ON DELETE CASCADE,
  PRIMARY KEY (concept_id, needs_id), CHECK (concept_id <> needs_id));
CREATE TABLE source_links (
  id INTEGER PRIMARY KEY, concept_id TEXT NOT NULL REFERENCES concepts(id) ON DELETE CASCADE,
  file_id TEXT NOT NULL REFERENCES files(id) ON DELETE CASCADE,
  label TEXT NOT NULL DEFAULT '', first_page INTEGER NOT NULL, last_page INTEGER NOT NULL,
  created_at TEXT NOT NULL, CHECK (first_page >= 1 AND last_page >= first_page));
CREATE TABLE items (
  id TEXT PRIMARY KEY, concept_id TEXT NOT NULL REFERENCES concepts(id) ON DELETE CASCADE,
  skill TEXT NOT NULL, familiarity TEXT NOT NULL CHECK (familiarity IN ('same','changed','unfamiliar')),
  kind TEXT NOT NULL CHECK (kind IN ('written','numeric')),
  origin TEXT NOT NULL CHECK (origin IN ('pack','own','imported')),
  body TEXT NOT NULL, meaning TEXT NOT NULL, meaning_revision INTEGER NOT NULL DEFAULT 1,
  retired INTEGER NOT NULL DEFAULT 0, created_at TEXT NOT NULL);
CREATE INDEX items_concept ON items(concept_id);
-- "Is this question sound?" One row per answer, newest wins.
CREATE TABLE item_checks (
  id INTEGER PRIMARY KEY, item_id TEXT NOT NULL, meaning_revision INTEGER NOT NULL,
  verdict TEXT NOT NULL CHECK (verdict IN ('sound','faulty','unsure')), note TEXT NOT NULL DEFAULT '',
  at TEXT NOT NULL);
CREATE INDEX item_checks_item ON item_checks(item_id, id);
CREATE TABLE paths (
  concept_id TEXT PRIMARY KEY REFERENCES concepts(id) ON DELETE CASCADE,
  path TEXT NOT NULL CHECK (path IN ('learn','revise','solid')),
  stage TEXT NOT NULL DEFAULT '', chosen_by TEXT NOT NULL, at TEXT NOT NULL);

-- What happened. Attempts and marks are only ever added.
CREATE TABLE attempts (
  id INTEGER PRIMARY KEY, concept_id TEXT NOT NULL, skill TEXT NOT NULL,
  item_id TEXT NOT NULL, item_key TEXT NOT NULL, meaning_revision INTEGER NOT NULL,
  snapshot TEXT NOT NULL,
  purpose TEXT NOT NULL CHECK (purpose IN ('placement','first','retest','repair','extra')),
  familiarity TEXT NOT NULL, seen_before INTEGER NOT NULL, gave_up INTEGER NOT NULL DEFAULT 0,
  answer TEXT NOT NULL, confidence TEXT CHECK (confidence IN ('guessing','fairly','certain')),
  hints_used INTEGER NOT NULL DEFAULT 0, book_opened INTEGER NOT NULL DEFAULT 0,
  active_seconds INTEGER NOT NULL, answer_result TEXT NOT NULL CHECK (answer_result IN ('correct','incorrect','not_applicable')),
  corrected_rounding INTEGER NOT NULL DEFAULT 0, at TEXT NOT NULL, day TEXT NOT NULL);
CREATE INDEX attempts_concept ON attempts(concept_id, id);
CREATE TABLE marks (
  id INTEGER PRIMARY KEY, attempt_id INTEGER NOT NULL REFERENCES attempts(id) ON DELETE CASCADE,
  lines TEXT NOT NULL, method TEXT CHECK (method IN ('valid','invalid','unsure')),
  also_right INTEGER NOT NULL DEFAULT 0,
  mistake TEXT CHECK (mistake IN ('gap','forgot','slip','misread')),
  difficulty TEXT CHECK (difficulty IN ('easy','right','hard')), at TEXT NOT NULL);
CREATE INDEX marks_attempt ON marks(attempt_id, id);
-- The student may disagree. Stored beside the attempt, newest wins; 'clear' removes the disagreement.
CREATE TABLE attempt_notes (
  id INTEGER PRIMARY KEY, attempt_id INTEGER NOT NULL REFERENCES attempts(id) ON DELETE CASCADE,
  decision TEXT NOT NULL CHECK (decision IN ('pass','miss','ignore','clear')),
  reason TEXT NOT NULL DEFAULT '', at TEXT NOT NULL);
CREATE TABLE attempt_tags (attempt_id INTEGER NOT NULL REFERENCES attempts(id) ON DELETE CASCADE,
  repaired_at TEXT NOT NULL, PRIMARY KEY (attempt_id));
CREATE TRIGGER attempts_never_edited BEFORE UPDATE ON attempts BEGIN SELECT RAISE(ABORT, 'attempts are never edited'); END;

CREATE TABLE activity (
  id INTEGER PRIMARY KEY, concept_id TEXT, kind TEXT NOT NULL, seconds INTEGER NOT NULL, at TEXT NOT NULL, day TEXT NOT NULL);
CREATE TABLE drafts (item_key TEXT PRIMARY KEY, text TEXT NOT NULL, at TEXT NOT NULL);
CREATE TABLE feedback (
  id INTEGER PRIMARY KEY, kind TEXT NOT NULL, text TEXT NOT NULL DEFAULT '', screen TEXT NOT NULL DEFAULT '',
  concept_id TEXT, item_id TEXT, app_version TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'open'
    CHECK (status IN ('open','done')), at TEXT NOT NULL);
-- What was recommended, why, and what was chosen. Raw material for judging or learning a policy later.
CREATE TABLE decisions (
  id INTEGER PRIMARY KEY, policy TEXT NOT NULL, at TEXT NOT NULL, day TEXT NOT NULL,
  candidates TEXT NOT NULL, recommended TEXT, chosen TEXT NOT NULL, propensity REAL);
