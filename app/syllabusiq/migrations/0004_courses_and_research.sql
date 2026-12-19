-- Courses from a website, and research projects.

-- A course is also a row in books and files, so that search, citations, the tutor, notes and concepts work on it unchanged.
-- One lesson is one page. A lesson keeps its page number for good, because notes and links point at it.
CREATE TABLE courses (
  file_id TEXT PRIMARY KEY REFERENCES files(id) ON DELETE CASCADE,
  source TEXT NOT NULL UNIQUE, home TEXT NOT NULL, version TEXT NOT NULL DEFAULT '', body TEXT NOT NULL, fetched_at TEXT NOT NULL);
CREATE TABLE course_lessons (
  file_id TEXT NOT NULL REFERENCES courses(file_id) ON DELETE CASCADE, lesson_id TEXT NOT NULL, page INTEGER NOT NULL,
  hash TEXT NOT NULL, gone INTEGER NOT NULL DEFAULT 0, changed_at TEXT,
  PRIMARY KEY (file_id, lesson_id), UNIQUE (file_id, page));
-- What you say you have done. Never evidence of understanding.
CREATE TABLE course_progress (
  file_id TEXT NOT NULL REFERENCES courses(file_id) ON DELETE CASCADE, kind TEXT NOT NULL CHECK (kind IN ('lesson','exercise')), item_id TEXT NOT NULL,
  status TEXT NOT NULL CHECK (status IN ('started','done')), place REAL NOT NULL DEFAULT 0, at TEXT NOT NULL,
  PRIMARY KEY (file_id, kind, item_id));

CREATE TABLE research_projects (
  id INTEGER PRIMARY KEY, title TEXT NOT NULL, stage TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active','parked')), at TEXT NOT NULL, last_at TEXT NOT NULL);
CREATE TABLE research_answers (
  project_id INTEGER NOT NULL REFERENCES research_projects(id) ON DELETE CASCADE, question TEXT NOT NULL, text TEXT NOT NULL, at TEXT NOT NULL,
  PRIMARY KEY (project_id, question));
CREATE TABLE research_searches (
  id INTEGER PRIMARY KEY, project_id INTEGER NOT NULL REFERENCES research_projects(id) ON DELETE CASCADE, words TEXT NOT NULL, catalogue TEXT NOT NULL, outcome TEXT NOT NULL DEFAULT '', at TEXT NOT NULL);
-- Everything found, with how far it can be trusted. about_id: the gap or statement that it speaks for or against.
CREATE TABLE research_findings (
  id INTEGER PRIMARY KEY, project_id INTEGER NOT NULL REFERENCES research_projects(id) ON DELETE CASCADE,
  tag TEXT NOT NULL CHECK (tag IN ('unverified','lead','verified','metric','conflict','gap','blocker','venue','cost')),
  text TEXT NOT NULL, title TEXT NOT NULL DEFAULT '', authors TEXT NOT NULL DEFAULT '', year TEXT NOT NULL DEFAULT '', venue TEXT NOT NULL DEFAULT '',
  url TEXT NOT NULL DEFAULT '', place TEXT NOT NULL DEFAULT '', read_on TEXT, details TEXT NOT NULL DEFAULT '{}',
  about_id INTEGER REFERENCES research_findings(id) ON DELETE SET NULL, stands TEXT CHECK (stands IN ('for','against')),
  status TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open','settled')), at TEXT NOT NULL);
CREATE INDEX research_findings_project ON research_findings(project_id, tag);
-- What to learn for a project: a course topic, a lesson, a place in a book, or a concept.
CREATE TABLE research_links (
  id INTEGER PRIMARY KEY, project_id INTEGER NOT NULL REFERENCES research_projects(id) ON DELETE CASCADE, kind TEXT NOT NULL CHECK (kind IN ('topic','place','concept')),
  file_id TEXT REFERENCES files(id) ON DELETE CASCADE, ref TEXT NOT NULL, label TEXT NOT NULL, at TEXT NOT NULL, UNIQUE (project_id, kind, file_id, ref));
