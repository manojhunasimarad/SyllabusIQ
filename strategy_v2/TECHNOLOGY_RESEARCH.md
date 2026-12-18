# Technology research

Checked on 18 December 2026 from project pages, with web searches where noted. **Nothing was installed or benchmarked for this review.** The only measurements are from M0. Licence notes are a plain reading, not legal advice.

## Summary

| Area | Now | Later, if needed |
|---|---|---|
| Interface | React, TypeScript, Vite, PDF.js | Same |
| Server | Python, FastAPI | Same |
| Storage | SQLite | Same |
| Book metadata | PyMuPDF 1.28.0 | pypdfium2 if we ever distribute |
| Finding pages | Pack links, outline, index | FTS5, then embeddings |
| Document structure | **None** | Compare MinerU basic, Docling and our rules |
| Equations | The PDF page itself | Image to LaTeX, labelled as interpretation |
| Scanned books | Not supported | OCR through the chosen parser |
| Local model | **None** | `qwen3.5` 2B or 4B, if they pass |
| Knowledge graph | Two SQLite tables | Same |
| Agents | None | None planned |

## Document parsing

| Tool | Runs here? | Licence | Good | Concern |
|---|---|---|---|---|
| **Our rules on PyMuPDF** | Yes, measured | PyMuPDF: AGPL or commercial | Fast, inspectable | 29 of 70 real paragraphs correct |
| **[MinerU 4](https://github.com/opendatalab/MinerU) basic** | Should: CPU, 2 GB RAM, about 0.8 GB of models | Apache 2.0 with [added terms](https://raw.githubusercontent.com/opendatalab/MinerU/master/LICENSE.md): attribution for online services, and a licence above large commercial thresholds | Built for layout and formulas; detects margin notes | Telemetry on by default. Higher tiers need 8 GB RAM or more |
| **[Docling](https://github.com/docling-project/docling)** | Probably. Not tested | Code MIT; models have their own licences | Runs offline; also reads EPUB and HTML | Formula-to-LaTeX is a separate step, off by default |
| **[Marker](https://github.com/datalab-to/marker)** | Fast mode on CPU | Code Apache 2.0; model weights under a modified Open Rail-M licence | Equations to LaTeX | Commercial limits on weights |
| **[PaddleOCR-VL](https://huggingface.co/PaddlePaddle/PaddleOCR-VL)** | Uncertain. Memory needs not stated | Apache 2.0 | About 1B parameters; strong published scores | Could be slow on CPU |
| **[PyMuPDF Layout](https://pypi.org/project/pymupdf-layout/)** | Yes, CPU only | PolyForm Noncommercial on PyPI | Fits our current library | Rules out commercial use without a licence |

**Decision: use no parser in the first two releases.** When paragraph structure is needed, compare MinerU basic, Docling and our rules on the same hand-labelled pages. The winner must beat our rules clearly and run in the memory available.

On one public benchmark, the newest document models [score well above older tools](https://arxiv.org/pdf/2601.21957). Those scores come from their makers, and cover mixed documents instead of our textbooks.

**Prefer better input to better parsing.** If you own a book as EPUB or HTML, paragraphs are already marked. Many research papers also have an HTML version. This should be tried before any OCR. EPUB pages do not match printed pages, so citations would use sections.

## What the PDF already provides

Measured on `mml-book.pdf`:

| Built-in structure | Found | Use |
|---|---|---|
| Outline | 104 entries in three levels | Book map |
| Internal links | 3,306, all resolved | Draft prerequisites |
| Index | Present and linked to pages | Concept to page lookup |
| Page labels | Present | Printed page numbers |
| Accessibility tags | **None** | No structure for paragraphs or reading order |

Other books may have less. This must be checked for each book.

## Reader

| Option | Verdict |
|---|---|
| **PDF.js display layer with our page component** | Chosen. Apache 2.0, offline, precise control |
| PDF.js ready-made viewer | Quicker start, but brings its own toolbar and highlighting. Reasonable for the first release if time is short |
| Convert the book to web pages | Rejected. Needs reliable parsing, and mathematics would break |
| Plugin for an existing reader | Less work, but hard to connect with attempts and retests |

## Storage, search and graph

| Option | Verdict |
|---|---|
| **SQLite with FTS5** | Chosen. One file, offline, simple backup |
| Exact NumPy vector search | Keep the decision. Not needed yet |
| ChromaDB or another vector database | Not needed for a few thousand passages |
| Neo4j or another graph database | Rejected. A few hundred links fit in a table |

Model-made prerequisite links are unreliable without checking. I did not find a clear published accuracy figure for textbooks. So links come from the pack author, with the book's own cross-references as hints.

## Retrieval and RAG

RAG matters when the student asks open questions about a book. The first release has none, because each question already knows its pages. When it returns:

- cite pages first, and paragraphs only if a parser passes;
- tune on questions written by someone other than the model;
- keep text search as the baseline to beat. M0 found 38 of 50 for text search, 44 for embeddings, and no clear gain from combining them.

## Language models

M0, on this laptop:

| | qwen3.5 2B | qwen3.5 4B |
|---|---|---|
| Fully correct teaching answers, out of 10 | 2 to 4 | 6 to 7 |
| Speed on GPU | 72 tokens/s | 8 to 9 tokens/s |
| First word, once loaded | 2.5 s | 6.7 s |
| Free memory at its lowest | 4 MB | 440 MB |

The fast model is not accurate enough, and the better one is too slow for conversation. Both may improve with checked answers supplied in the prompt, which is how [the successful Harvard tutor](https://pmc.ncbi.nlm.nih.gov/articles/PMC12179260/) worked. That is worth testing, and is the first model experiment I would run.

[MathTutorBench](https://arxiv.org/abs/2502.18940) reports that solving ability does not automatically make a model a good tutor. Choosing a model by its mathematics score would therefore be a mistake.

**Multimodal models** read all seven clean equation images correctly in M0. Reading real crops, handwriting and diagrams is untested.

**A frontier cloud model would teach better.** It conflicts with your privacy rule and the no-paid-services rule, so I do not recommend it inside the app. Using Claude during development to draft packs is different, because no private text is involved.

## Hardware

| | Finding |
|---|---|
| GTX 1650, 4 GB | Runs the 2B model fully and half of the 4B model |
| Tesla V100 | NVIDIA's driver branch 580 is [the last to support it, until mid-2028](https://developer.nvidia.com/blog/navigating-gpu-architecture-support-a-guide-for-nvidia-cuda-developers). CUDA 13 cannot build for it. A poor long-term base |
| Jetson Orin Nano Super, 8 GB shared | [102 GB/s memory, 7 to 25 W, listed at $249](https://developer.nvidia.com/blog/nvidia-jetson-orin-nano-developer-kit-gets-a-super-boost/). Check current price and stock. Suitable as a small model server, not a faster desktop |

## Licences and upkeep

- **Personal use:** nothing in the first release creates a licensing problem that I found.
- **Sharing the app:** PyMuPDF's AGPL would require releasing the app's source under compatible terms, or buying a licence. [pypdfium2](https://pypdfium2.readthedocs.io/) is the permissive alternative (Apache 2.0 or BSD 3-Clause).
- **Book text:** the MML PDF's own notice limits it to personal use. Packs contain no book text.
- **Interview collections:** a free website is not free to copy. The [ML interviews book](https://github.com/chiphuyen/ml-interviews-book) carries a copyright notice and no licence that I could find, so link to it and write our own questions.
- **Upkeep:** each parser brings model files, large dependencies and format changes. MinerU has already [changed its output format](https://opendatalab.github.io/MinerU/reference/output_files) between versions. That is another reason to wait.

## Not verified

- Speed or accuracy of any parser other than ours.
- Whether MinerU works fully offline after setup.
- Glassdoor's and Reddit's current terms, from their own pages.
- Laptop memory compatibility for an upgrade.
