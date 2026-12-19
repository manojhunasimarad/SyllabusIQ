# Research foundation

Design, 19 December 2026. **First part built in 0.5.0,** at the owner's request, before the tutor had passed its gate. Section 7 says what exists.

Based on the owner's "General-purpose research workflow engine" and message of the same day. **Not received:** the Q1 Research Mentor, Institutional Student Benefits and Career Development documents. The screenshots arrived, and their nine tags are now the core of the method. Sections 5 and 6 are a first reading of the message and will change when they arrive.

## 1. Four areas, one foundation

| Area | Answers | Owns |
|---|---|---|
| Learning Companion | Do I understand this? | Books, concepts, practice (exists) |
| Research Mentor | What is known, what is open, is my idea sound? | Projects, questions, papers, claims, gaps |
| Experiment Workspace | What did I run, and what does it show? | Hypotheses, runs, results |
| Student & Career Advantage | What can I use or apply for, and by when? | Benefits, venues, openings, evidence of skills |

They share one set of records, so nothing is typed or built twice:

| Shared record | Used for |
|---|---|
| **Source** | A book page, paper, web page or own result, with its identifier, where it came from and the date it was read |
| **Claim** | One statement, the sources for and against it, and its standing: *verified*, *interpretation*, *hypothesis* or *speculation* |
| **Blocker** | What is stuck, which task, how badly, the alternatives, the cost, the state |
| **Opportunity** | A venue, benefit, grant or opening, with its official page, deadline and **date checked** |
| **Document text** | The existing PDF reader, search, citations and checks, in a separate collection for papers |

A gap is a claim. A venue and a student discount are both opportunities. A missing paper and a missing GPU are both blockers.

## 2. Rules

1. **Only code creates a paper record**, from a catalogue's reply or a file the owner adds. The model can never add a paper, author, DOI or number.
2. A summary is marked *not verified* until the owner opens the original. *Verified* needs a source and the place in it.
3. "Nothing found" is recorded with the catalogues, words and date. It is never called novelty.
4. A result needs a run, and a run needs its configuration, code version and data version.
5. Deadlines, fees and rankings show the official page and the date checked, and are called old after 30 days.
6. Nothing is submitted, registered, paid or signed up for.
7. Institutional access means the owner signs in to the library in their own browser and adds the PDF. The app stores no password, and downloads nothing from a publisher.

## 3. Conflict with an approved rule

**Settled in 0.5.0 in a simpler way:** the app opens each catalogue in the owner's own browser, and writes down the words and the date. It contacts no catalogue itself. What follows is kept for later, in case typing in papers by hand becomes a burden.

Today the app contacts nothing but Ollama on this laptop. Finding papers needs the internet. **Recommendation:** a separate process, off until switched on, that may contact only named catalogues, sends only the search words shown on screen, and has no access to books, notes or answers. The tutor keeps its "no outside requests" test.

| Source | Way in |
|---|---|
| OpenAlex, Crossref, arXiv, Semantic Scholar | Their public interfaces, within their limits. Check current terms and keys when building |
| IEEE Xplore, ACM, Springer, ScienceDirect | Records through the catalogues above. Full text through the owner's own access |
| Google Scholar | It has no public interface, so the app opens the search in the browser, and the owner adds what they choose |

## 4. It teaches research

Each stage asks for the owner's own attempt first, then criticises it, as the tutor does with a checking question. The stages can be taken in any order.

| Stage | The owner does | The mentor asks or checks |
|---|---|---|
| Idea | States the problem in two sentences | Who has it? What would show that you are wrong? |
| Question | Writes a question and hypothesis | Can it be measured? What is assumed? |
| Search | Chooses words and alternatives | Which terms do other fields use? What was left out? |
| Reading | Answers, for each paper: problem, method, evidence, limits | Compares each answer with the paper's own sentences |
| Comparison | Fills the matrix | Empty cells, results that disagree, metrics that share a name but differ |
| Gap | Writes "X is not known because…" | The closest three papers, and what would close the gap |
| Feasibility | Lists data, hardware, time, baselines | Compares directions with the resources at hand |
| Experiment | Fixes the plan before running | Missing baselines, data leakage, too few runs, no ablation |
| Writing | Writes claims, each tied to a source or run | Claims without evidence |

**Limit:** a 2B model cannot judge novelty or methods. Lists, matching and missing pieces are checked by code. The model asks questions and restates, and its criticism is labelled as a prompt to think.

## 5. Publication (Q1) — waiting for the document

Work back from the venue: read three recent papers there, list what they all have (baselines, ablations, statistics), and compare the project with that list. Quartiles differ by subject and year, so each is stored with its source, subject, year and date checked. Watch for journals that cannot be found in the index they claim.

## 6. Student benefits and career — waiting for the documents

Opportunities with eligibility, how to prove it, expiry and official page. Career evidence links a skill to something real: a run, a repository, a paper draft, or a concept with delayed retests. It never claims more than that record shows.

## 7. Order of building

| Step | Delivers | State |
|---|---|---|
| R1 | Projects, stages, the owner's answers, critic, what to learn first | **Built** |
| R2 | Findings with tags and rules, BibTeX, CSV and Markdown export | **Built.** Not built: paper PDFs tied to a project with reading questions, import of BibTeX or DOI |
| R3 | Catalogue search in its own process | Not built. Searches open in the browser instead |
| R4 | Comparison table, gaps with evidence for and against, conflicts, blockers | **Built** |
| R5 | Records of experiment runs: configuration, code version, data version, result | Not built. The plan stage exists |
| R6 | Venues and costs as findings that grow old | **Built** in a simple form. Student benefits and career wait for the documents |

Research indexing waits while the tutor is answering, and the tutor never searches papers unless asked.

## 8. The tutor's gate

1. The unit suite passes under Windows Python, and every startup and data check in `WindowsCheck.bat` passes.
2. The 28-task exam: at least 24, twice in a row, with no wrong verdict on a statement and no sum left wrong without a warning.
3. On the real textbook: at least 80% of answers without a problem, and no invented source or page.
