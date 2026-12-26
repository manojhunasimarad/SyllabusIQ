-- Public stars only, scoped to a research project and one daily observation.
CREATE TABLE research_repo_snapshots (
  project_id INTEGER NOT NULL REFERENCES research_projects(id) ON DELETE CASCADE,
  repository TEXT NOT NULL,
  captured_on TEXT NOT NULL,
  stars INTEGER NOT NULL CHECK (stars >= 0),
  PRIMARY KEY (project_id, repository, captured_on));
CREATE INDEX research_repo_snapshots_project ON research_repo_snapshots(project_id, captured_on);
