# Learning science review

Searched on 18 December 2026. This is a focused review, not a systematic one. **I read most sources as abstracts or summaries**; the references say which I read further. Effect sizes (g or d) describe averages across studies. They do not predict what one student will gain.

## What the evidence supports

| Principle | Established finding | Limits | What the product does |
|---|---|---|---|
| **Retrieval practice** | Better than restudy across 118 articles [1]. In school classrooms, g = 0.37 [2] | **For mathematics, g = 0.18 and not reliable**, from 7 studies [3] | Asks before showing. Tests problems and explanations, not only facts |
| **Spacing** | For mathematics, g = 0.28 over 27 studies [3]. The best gap grows with how long you must remember [4] | One university study found no benefit for a mathematical procedure [5] | Retests after 2, 7 and 14 days, limited by the interview date |
| **Interleaving** | For mathematics, g = 0.34 [6]. A trial in 54 school classes found d = 0.83 [7] | Helps most when problem types are easily confused. Little support for expository text [6] | Mixes similar concepts in retests. Does not mix during first learning |
| **Self-explanation** | g = 0.55 over 69 effects [8] | Prompt quality matters | Asks "why does this step follow?" |
| **Worked examples** | For mathematics, g = 0.48 [9] | Helps novices. With strong prior knowledge, less help works better [10] | Example first if the diagnostic fails; question first if it succeeds |
| **Questions before reading** | g = 0.54 on what was asked, 0.04 on everything else [11] | Narrows attention | One or two questions, only about the essential points |
| **Building concept maps** | Building: g = 0.72. Studying a finished map: 0.43 [12] | Takes time | Later experiment: the student draws links from memory |
| **Highlighting your own text** | Memory g = 0.36, comprehension 0.20 [13] | An influential review rated it low in usefulness [14] | Keeps it simple, and turns each mark into a task |
| **Transfer** | Testing transfers on average, d = 0.40 [15] | Weakest for untested material; may vanish when conditions are unfavourable [15] | Tests each kind of task directly, and changes the question each time |

## Principles that guide design without a single effect size

**Cognitive load.** New material competes for limited working memory, so the app shows one layer of help at a time and no side panel by default. Too much simplification is also harmful once the student has the basics. This follows from findings 9 and 10.

**Metacognition.** Students are poor judges of their own learning. In a physics study, those taught by active methods learned more but *felt* they had learned less [16]. So the app asks for confidence before revealing the answer, and shows the mismatch. It also warns that effort may feel like failure.

**Desirable difficulty.** Difficulty helps when it makes the student think about the right thing and they can eventually succeed. Confusing notation or a missing prerequisite is just difficulty. Two failures in a row therefore lower the level instead of repeating the question.

**Elaborative interrogation.** Asking "why is this true?" resembles self-explanation. I treat it as the same feature and make no separate claim for it.

## AI tutoring: the evidence points both ways

| Study | Finding | Lesson |
|---|---|---|
| Nearly 1,000 high school students [17] | With a plain chatbot, practice scores rose 48%, but scores without it were **17% worse** than for students who never had it. A version with safeguards largely removed the harm | Better practice is not better learning. Always test without help |
| 194 Harvard physics students [18] | An AI tutor beat active classes, with an estimated effect of 0.63 or more | Its prompts contained expert-written solutions, and the authors did not rely on the model for answers |
| Five open models of 7B to 14B [19] | Tutoring hardly changed when they were given the wrong diagnosis of the student's error | Models larger than ours may ignore what they are told about the student |
| M0 on this laptop | The 2B model gave 2 to 4 fully correct answers out of 10; the 4B model gave 6 to 7 | Not enough to teach unsupervised |

The safeguarded tutor prevented harm, but did not beat ordinary practice on the later test. The Harvard result used a frontier model, expert material and short lessons. **Neither shows that a small local model will help.**

Computer tutors of the older, carefully written kind have good results: a median gain of 0.66 standard deviations over 50 evaluations [20]. That supports checked content and step-by-step structure, which is what the first release uses.

## Book order or adaptive order?

- A meta-analysis found that giving learners control over educational software had almost no average effect, about g = 0.05 [21].
- I found no study comparing textbook order with adaptive order for a mathematics book.
- In *Mathematics for Machine Learning*, links between chapters 2 to 12 point backwards 282 times and forwards 146 times, so its order carries real but not strict dependency.

**My conclusion, medium confidence:** use the goal and missing prerequisites to choose sections, and keep the author's order within them.

## What I reject

- **Learning styles.** No adequate evidence [22].
- **Bloom's "two sigma" as a promise.** Later reviews find far smaller effects [20].
- **Completion, time or streaks as learning.** None is a measure of performance.
- **One strategy for everybody.** Prior knowledge changes what helps [10].

## Product hypotheses, not findings

These are my design guesses. None has been shown by the studies above.

| Hypothesis | Test |
|---|---|
| Attempt, targeted reading and retest beats ordinary study for the same time | Paired trial in [VALIDATION_STRATEGY.md](VALIDATION_STRATEGY.md) |
| An hour per concept is enough | Timed in the trial |
| Intervals of 2, 7 and 14 days are suitable | Compare pass rates at each gap |
| Two successes at least three days apart are a useful sign of "holding" | Check against a test weeks later |
| Students can mark themselves point by point | Compare with blind marking |
| Three action marks are used more than seven categories | Compare on paper |
| A visible cut line reduces anxiety | Interviews |

**The most uncomfortable point:** retrieval practice is the centre of this design, and its direct evidence in mathematics is thin. That is why the first milestone is a trial of the loop, not software.

## References

"Summary" means I read the abstract or a search summary of it. "Page" means I queried the article's page or its database record directly.

| | Source | Read |
|---|---|---|
| 1 | Adesope, Trevisan and Sundararajan (2017). [Rethinking the use of tests](https://rex.libraries.wsu.edu/esploro/outputs/journalArticle/Rethinking-the-Use-of-Tests-A/99900601154801842). *Review of Educational Research* 87(3) | Summary |
| 2 | Ruitenburg et al. (2026). [Retrieval, distributed and interleaved practice in authentic classrooms](https://doi.org/10.1007/s10648-026-10225-5). *Educational Psychology Review*. 53 studies, primary and secondary schools | Abstract |
| 3 | Murray, Horner and Göbel (2025). [Spacing and retrieval practice for mathematics](https://eric.ed.gov/?id=EJ1478558). *Educational Psychology Review* 37(3) | Page |
| 4 | Cepeda et al. (2008). [A temporal ridgeline of optimal retention](https://pubmed.ncbi.nlm.nih.gov/19076480/). *Psychological Science* 19(11). Facts, not mathematics | Summary |
| 5 | Ebersbach and Barzagar Nazari (2020). [No robust effect of distributed practice on mathematical procedures](https://www.frontiersin.org/articles/10.3389/fpsyg.2020.00811/full). *Frontiers in Psychology* 11. 235 students | Page |
| 6 | Brunmair and Richter (2019). [Similarity matters](https://pubmed.ncbi.nlm.nih.gov/31556629/). *Psychological Bulletin* 145 | Abstract |
| 7 | Rohrer et al. (2020). [Interleaved mathematics practice](https://ies.ed.gov/use-work/awards/efficacy-study-interleaved-mathematics-practice). *Journal of Educational Psychology* 112(1). 7th grade | Summary |
| 8 | Bisra et al. (2018). [Inducing self-explanation](https://doi.org/10.1007/s10648-018-9434-x). *Educational Psychology Review* | Summary |
| 9 | Barbieri et al. (2023). [Worked examples and mathematics performance](https://link.springer.com/content/pdf/10.1007/s10648-023-09745-1.pdf). *Educational Psychology Review* 35 | Summary |
| 10 | Tetzlaff et al. (2025). [Expertise reversal effect](https://doi.org/10.1016/j.learninstruc.2025.102142). *Learning and Instruction*. Novices d = 0.505 with more help; experts −0.428 | Abstract |
| 11 | St. Hilaire et al. (2024). [Prequestioning meta-analysis](https://doi.org/10.3758/s13423-023-02353-8). *Psychonomic Bulletin & Review* | Summary |
| 12 | Schroeder et al. (2018). [Studying and constructing concept maps](https://link.springer.com/doi/10.1007/s10648-017-9403-9). *Educational Psychology Review* 30 | Summary |
| 13 | Ponce, Mayer and Méndez (2022). [Learner-generated and instructor-provided highlighting](https://doi.org/10.1007/s10648-021-09654-1). *Educational Psychology Review* 34 | Summary |
| 14 | Dunlosky et al. (2013). [Effective learning techniques](https://doi.org/10.1177/1529100612453266). *Psychological Science in the Public Interest* 14(1) | Summary |
| 15 | Pan and Rickard (2018). [Transfer of test-enhanced learning](https://doi.org/10.1037/bul0000151). *Psychological Bulletin* 144(7) | Abstract |
| 16 | Deslauriers et al. (2019). [Actual learning versus feeling of learning](https://pubmed.ncbi.nlm.nih.gov/31484770/). *PNAS* 116(39) | Summary |
| 17 | Bastani et al. (2025). [Generative AI without guardrails can harm learning](https://ideas.repec.org/a/nas/journl/v122y2025pe2422633122.html). *PNAS* 122(26) | Abstract |
| 18 | Kestin et al. (2025). [AI tutoring outperforms in-class active learning](https://pmc.ncbi.nlm.nih.gov/articles/PMC12179260/). *Scientific Reports* 15 | Page |
| 19 | Lee et al. (2026). [MisconceptDialogue](https://aclanthology.org/2026.aacl-long.112.pdf). AACL. Simulated students, so not evidence about real learning | Abstract |
| 20 | Kulik and Fletcher (2016). [Effectiveness of intelligent tutoring systems](https://journals.sagepub.com/doi/abs/10.3102/0034654315581420). *Review of Educational Research* 86. On Bloom, see also this [critical review](https://nintil.com/bloom-sigma/) | Summary |
| 21 | Karich, Burns and Maki (2014). Updated meta-analysis of learner control. The figure comes from a [secondary summary](https://corwinvisiblelearningsolutions.sagepub.com/support/solutions/articles/7000090422-i-am-curious-about-the-poor-student-achievement-outcomes-associated-with-student-control-over-learnin) | Secondary |
| 22 | Pashler et al. (2008). [Learning styles: concepts and evidence](https://pubmed.ncbi.nlm.nih.gov/26162104/). *Psychological Science in the Public Interest* 9(3) | Summary |
