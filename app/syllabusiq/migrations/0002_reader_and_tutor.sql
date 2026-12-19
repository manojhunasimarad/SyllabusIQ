-- The textbook reader, search inside books, the local AI tutor, notes and reading memory.

-- Text taken from the PDF. Can be deleted and made again from the file.
CREATE TABLE file_text (
  file_id TEXT PRIMARY KEY REFERENCES files(id) ON DELETE CASCADE,
  status TEXT NOT NULL CHECK (status IN ('waiting','working','ready','failed','no_reader')),
  pages_done INTEGER NOT NULL DEFAULT 0, pages_bad INTEGER NOT NULL DEFAULT 0, at TEXT NOT NULL);
CREATE TABLE pages (
  file_id TEXT NOT NULL REFERENCES files(id) ON DELETE CASCADE, page INTEGER NOT NULL,
  quality TEXT NOT NULL CHECK (quality IN ('good','garbled','image','empty')), text TEXT NOT NULL,
  PRIMARY KEY (file_id, page)) WITHOUT ROWID;
CREATE TABLE pieces (id INTEGER PRIMARY KEY, file_id TEXT NOT NULL REFERENCES files(id) ON DELETE CASCADE, page INTEGER NOT NULL, text TEXT NOT NULL);
CREATE INDEX pieces_page ON pieces(file_id, page);
CREATE VIRTUAL TABLE pieces_fts USING fts5(heading, text, tokenize = 'porter unicode61');
CREATE TRIGGER pieces_gone AFTER DELETE ON pieces BEGIN DELETE FROM pieces_fts WHERE rowid = old.id; END;

-- Reading memory. None of this is evidence of understanding.
CREATE TABLE reading (file_id TEXT PRIMARY KEY REFERENCES files(id) ON DELETE CASCADE, page INTEGER NOT NULL, zoom TEXT NOT NULL DEFAULT 'page-width', at TEXT NOT NULL);
CREATE TABLE page_reads (file_id TEXT NOT NULL REFERENCES files(id) ON DELETE CASCADE, page INTEGER NOT NULL, seconds INTEGER NOT NULL, last_day TEXT NOT NULL, PRIMARY KEY (file_id, page));
CREATE TABLE bookmarks (id INTEGER PRIMARY KEY, file_id TEXT NOT NULL REFERENCES files(id) ON DELETE CASCADE, page INTEGER NOT NULL, label TEXT NOT NULL DEFAULT '', at TEXT NOT NULL, UNIQUE (file_id, page));

-- Conversations with the local AI. Kept when a book is removed, with the book's name.
CREATE TABLE conversations (
  id INTEGER PRIMARY KEY, kind TEXT NOT NULL CHECK (kind IN ('book','code')), file_id TEXT REFERENCES files(id) ON DELETE SET NULL,
  book_title TEXT NOT NULL DEFAULT '', page INTEGER, title TEXT NOT NULL, at TEXT NOT NULL, last_at TEXT NOT NULL);
CREATE INDEX conversations_file ON conversations(file_id, last_at);
CREATE TABLE messages (
  id INTEGER PRIMARY KEY, conversation_id INTEGER NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
  role TEXT NOT NULL CHECK (role IN ('you','ai')), text TEXT NOT NULL, mode TEXT NOT NULL DEFAULT '',
  about TEXT NOT NULL DEFAULT '{}',          -- you: selection, page, whether a picture was sent. ai: sources, checks, model, timing
  at TEXT NOT NULL);
CREATE INDEX messages_conversation ON messages(conversation_id, id);

-- Notes are the owner's. The book and page are copied in, so a note outlives the file.
CREATE TABLE notes (
  id INTEGER PRIMARY KEY, file_id TEXT REFERENCES files(id) ON DELETE SET NULL, book_title TEXT NOT NULL DEFAULT '', page INTEGER,
  quote TEXT NOT NULL DEFAULT '', text TEXT NOT NULL, kind TEXT NOT NULL CHECK (kind IN ('note','explanation')),
  message_id INTEGER, at TEXT NOT NULL);
CREATE INDEX notes_file ON notes(file_id, page);

-- "This is still hard." Open until the owner clears it.
CREATE TABLE difficulties (
  id INTEGER PRIMARY KEY, file_id TEXT REFERENCES files(id) ON DELETE CASCADE, page INTEGER, concept_id TEXT, text TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open','cleared')), at TEXT NOT NULL, cleared_at TEXT);

-- "Did that help?" on an AI answer. Used to judge the tutor, never the student.
CREATE TABLE answer_ratings (message_id INTEGER PRIMARY KEY REFERENCES messages(id) ON DELETE CASCADE, rating TEXT NOT NULL CHECK (rating IN ('clear','unclear','wrong')), at TEXT NOT NULL);
