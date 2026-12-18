# Pack quality report

18 December 2026. Covers [projection](packs/projection.yaml) (revision 3), [eigenvectors](packs/eigenvectors.yaml) (revision 1) and [SVD](packs/svd.yaml) (revision 1).

**All three packs are drafts. They were written by AI, and checked only by a program and by the AI that wrote them. No person has checked them.**

## What is in them

| | Projection | Eigenvectors | SVD | Total |
|---|---|---|---|---|
| Facts ("points") | 9 | 8 | 7 | 24 |
| Written questions | 8 | 8 | 8 | 24 |
| Numeric templates | 2 | 2 | 2 | 6 |
| Numeric variants | 8 | 8 | 8 | 24 |

Each pack also has objectives, prerequisites, an explanation, a prediction, a worked example, hints, misconceptions, solutions and marking lists.

## Checked by program

Run `python -X utf8 r0/tools/check_packs.py` to repeat it. The last run had no failures.

| Check | Result |
|---|---|
| All 24 numeric answers, recomputed exactly | Correct |
| Common mistakes tried on purpose | None is accepted in the variants tested |
| Worked examples, and every number in the quick questions | Correct |
| Facts and formulas on random cases: 197 for projection, 600 matrices for eigenvectors, 150 for SVD | No counterexample |
| Structure: permanent IDs, counts, every fact tested, marking list on every question | Correct |
| Runs of eight or more words shared with the book | None found |

The common mistakes tried were:

- **Projection:** forgetting to divide or invert, and adding separate projections.
- **Eigenvalues:** reading the diagonal, and flipping signs.
- **Singular values:** using the eigenvalues of A, forgetting the square root, and using row or column lengths.
- **Left singular vectors:** forgetting to divide.

**Limits:** random cases can disprove a statement, but cannot prove it. The overlap check finds copying, and is not a legal opinion.

## Checked by rereading (by the AI author)

I went through every proof line by line. These are the choices and edge cases that your check should look at hardest:

| Pack | Point to check |
|---|---|
| Projection | Every formula assumes a nonzero b, or independent columns. This is stated each time |
| Projection | "P = BBᵀ is right exactly when the columns are orthonormal" is true only because the question says the columns are a basis |
| Eigenvectors | "No real eigenvalues" depends on working with real numbers. The pack says so at the top |
| Eigenvectors | Independence is proved for two eigenvectors. The fact is stated for any number, without a full proof |
| Eigenvectors | Orthogonality is claimed only for **different** eigenvalues of a symmetric matrix |
| SVD | Two proofs assume a square matrix, to keep them short. The facts hold for any shape |
| SVD | The existence of the SVD is stated, not proved |
| SVD | "Both signs may change" applies to a nonzero singular value. Repeated singular values allow more freedom, which the pack does not cover |
| SVD | A singular value of 0.01 is called "nearly dependent". That is a judgement relative to 50 and 4 |

## Questions that may be unclear

| Question | Concern |
|---|---|
| `svd-explain-4` | "What does the 0 tell you" is open. The list accepts several forms |
| `eigenvectors-explain-4` | Asks for an explanation without calculation. A calculation is accepted as well |
| `projection-explain-4` | Expects the space of 50 values, which many students have not met in this form |
| `svd-explain-1` | Students may describe the circle and ellipse only. That passes if all three parts are identified |

## Not checked

- Whether the explanations teach well.
- Whether the questions are equally difficult across packs. I do not know.
- Every comparison with the book. Each pack lists what to confirm. The page numbers come from the PDF's own contents list.
- Whether the marking lists reject a valid answer I did not think of. This is the main job of your check and the reviewer's.

## Changes to the projection pack since revision 2

I added objectives, two quick prerequisite questions, two intuitive statements, short marking instructions, and worked solutions for each variant. Four explain questions gained a marking list. No ID, question or answer changed. Revision 2 stays in `final_spec/sample_pack/`.

The new fields extend the structure. No existing field was renamed or removed.
