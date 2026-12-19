# Final UX specification

> **19 December 2026: for one user.** After a first use, the result screen also asks "Is this question sound?" See [SINGLE_USER_REDESIGN.md](SINGLE_USER_REDESIGN.md). Proposed, not approved.

These are paper prototypes of the eight flows you asked for. **Nobody has tried them yet.**

| Flow | Release | Shown to students in R0? |
|---|---|---|
| Starting, 1 First-time learning, 2 Revision | 1 | Yes |
| 3 Interview or exam preparation | **2** | No |
| 4 Daily plan, 5 Attempt, 6 Repair and retest, 7 Gaps and prerequisites | 1 | Yes |
| 8 Highlighting marks | **2** | Only the comparison of three marks with seven colours |

Release 1 has no interview or exam mode, mixed round, timer, spoken answer or interview evidence, and its screens must not mention them.

## Rules for every screen

1. **One question, one main button.**
2. **No dashboard.** The home screen is today's session.
3. **Nothing appears uninvited** beside a book page.
4. **Say what was shown and what was missed**, in words. No scores, red crosses or streaks.
5. **Always offer a smaller step and a way out.** Stopping saves everything.
6. **Colour never carries meaning alone.**

Only three places exist: **Today**, **Concepts** and **Book**. Settings and export sit in a menu.

## Starting

```
+----------------------------------------------------------+
|  What brings you here?                                   |
|                                                          |
|  > Learn something new                                   |
|  > Refresh something I studied before                    |
|                                                          |
|  Have a date in mind? (optional)   [ date ]              |
+----------------------------------------------------------+
```

The choice sets which questions follow. It never decides what the student knows.

| Choice | Asked next |
|---|---|
| Learn | Which topic? How much time today? |
| Refresh | Which topics? |
| Either, with a date | Hours a day and rest day, so the plan can show a cut line |

Release 2 adds a third choice, "Prepare for an interview or exam".

**Placement** follows: one question per concept, at most six at a time. The rest continue on later days.

```
+----------------------------------------------------------+
|  Finding your starting point                     2 of 6  |
|                                                          |
|  You project x onto a line through b. What can you say   |
|  about the part that is left over?                       |
|  [ your answer                                        ]  |
|                                                          |
|  [I don't know this yet]                         [Next]  |
|  Not knowing is useful here. It saves you time later.    |
+----------------------------------------------------------+
```

## 1. First-time learning

Six small screens. The student can stop after any of them.

```
+----------------------------------------------------------+
|  1  TRY A GUESS                                          |
|  A straight road runs through the origin along (1, 1).   |
|  You stand at (4, 0). Which point on the road is         |
|  nearest to you? A guess is fine. It isn't marked.       |
|  [ (2, 2) ]                                   [Show me]  |
+----------------------------------------------------------+
|  2  THE IDEA                                             |
|  (picture: a point, a line, a right angle)               |
|  The nearest point is where your path meets the road     |
|  at a right angle. That point is the projection.         |
|  Checked by [name], [date]                    [Example]  |
+----------------------------------------------------------+
|  3  WORKED EXAMPLE                                       |
|  One step at a time. Each step has a "why?"              |
+----------------------------------------------------------+
|  4  YOUR TURN                                            |
|  An example with one step missing                        |
+----------------------------------------------------------+
|  5  READ                                                 |
|  Find out why the formula needs independent columns.     |
|  Section 3.8, from page 81                   [I'm done]  |
+----------------------------------------------------------+
|  6  CLOSE THE BOOK                                       |
|  In your own words, what is the projection of x onto U?  |
+----------------------------------------------------------+
```

**End of session**

```
+----------------------------------------------------------+
|  Today you explained projection without help.            |
|  Next: one quick question on Saturday.                   |
|  Not tested yet: computing it, deriving it.              |
|                                                [Finish]  |
+----------------------------------------------------------+
```

## 2. Revision

It begins with the question, not with the material.

```
+----------------------------------------------------------+
|  You studied this before. What do you remember?          |
|  Derive the projection of x onto the line through b.     |
|  [ your answer, or work on paper                      ]  |
|  [Hint]   [I need the basics]                   [Check]  |
+----------------------------------------------------------+

                after one missed point

+----------------------------------------------------------+
|  You had the right idea. One step was missing:           |
|  why you divide by b.b                                   |
|                                                          |
|  [One-line reminder]   [Show in the book]                |
|                                       [Try another one]  |
+----------------------------------------------------------+
```

Nothing else is explained, because the student already has the rest.

## 3. Interview or exam preparation (release 2)

**None of this is in release 1.** It is kept here so that the design is recorded.

**The opening round** has four mixed questions in 20 minutes. Topics are not named.

```
+----------------------------------------------------------+
|  Question 2 of 4                    [hide timer]  04:10  |
|  Your features have very different scales. What does     |
|  that do to PCA, and what would you do about it?         |
|  Answer aloud, then note your main points.               |
|  [ points                                             ]  |
|                                                  [Next]  |
+----------------------------------------------------------+
|  WHAT THIS ROUND SHOWED                                  |
|  Shown    PCA: explain                                   |
|  Missed   SVD: link to eigenvalues                       |
|  Not in this round: 11 target concepts                   |
|  One gap added to your plan.                 [See plan]  |
+----------------------------------------------------------+
```

- **Interview:** spoken answers, and follow-ups such as "why?" and "what if?".
- **Exam:** written answers, timed like the paper, with topics from the syllabus.
- Spoken answers are not recorded. The student marks them straight away from notes and memory.
- Interview evidence, with its source and label, appears here too.
- PCA is only an illustration. It is not one of the nine release 1 concepts.

## 4. Daily study plan

```
+----------------------------------------------------------+
|  Thursday                              about 55 minutes  |
|                                                          |
|  First    2 quick retests                        12 min  |
|  Then     Eigenvectors, new                      43 min  |
|           because SVD depends on it                      |
|                                                          |
|                        [ Start ]                         |
|                                                          |
|  Only have 10 minutes?              Change today's plan  |
+----------------------------------------------------------+
```

- At most three lines. In release 2, interview plans also reserve time for coding and system design, practised elsewhere.
- "Change today's plan" opens the full list with the cut line. It stays hidden otherwise.
- After a gap: "Welcome back. Here are three quick questions to see where you are." It does not count missed days.

## 5. Attempt and self-assessment

```
+----------------------------------------------------------+
|  A  ANSWER                                               |
|  How does the SVD differ from eigendecomposition?        |
|  [ your answer                                        ]  |
|  How sure are you?  ( ) guessing ( ) fairly ( ) certain  |
|  [Hint]                                         [Check]  |
+----------------------------------------------------------+
|  B  COMPARE                    your answer is locked     |
|  YOUR ANSWER              |  DID YOU SAY...              |
|  "SVD works for any       |  It exists for every matrix  |
|  matrix and gives two     |      (yes) (partly) (no)     |
|  orthogonal bases..."     |  Eigendecomposition needs a  |
|                           |  square matrix with enough   |
|                           |  independent eigenvectors    |
|                           |      (yes) (partly) (no)     |
|  [I think my answer is also right]                       |
+----------------------------------------------------------+
|  C  RESULT                                               |
|  Shown: SVD exists for every matrix                      |
|  Missed: when eigendecomposition fails                   |
|  You were certain, so this one is worth fixing.          |
|                                [Fix this now]   [Later]  |
+----------------------------------------------------------+
```

- The answer locks before the points appear.
- "Partly" counts as not yet shown. It also selects what to repair.
- The points say what an answer must show. Any valid wording, notation or route is accepted.
- "I think my answer is also right" saves the attempt as **needs review**. It counts neither way until settled.
- For a derivation, the list shows what the argument must establish, and the model solution is headed "One way to do it".
- A numeric answer is checked by code, and then the method is checked by the student:

```
+----------------------------------------------------------+
|  Your answer (1.5, 1.5, 0) is correct.  Checked by code  |
|                                                          |
|  One way: find b.x and b.b, divide, then multiply b.     |
|  Did you use a valid method?                             |
|       (yes)     (no, or I guessed)     (not sure)        |
+----------------------------------------------------------+
```

| Result | Message |
|---|---|
| Right answer, invalid method | "Right number, but not yet a reliable method. Let's fix that." |
| Wrong answer, sound method | "Your method works. There's a slip in the arithmetic. Try another one?" |
| Within rounding distance | "Close. Check your rounding." One correction is allowed |
- Judging each idea separately [reduced overconfidence](https://doi.org/10.1080/17470218.2010.502239) about definitions students had recalled wrongly. Students were overconfident even when marking other people's answers, so this reduces the problem and does not solve it.

## 6. Repair and retest

```
+----------------------------------------------------------+
|  FIX ONE THING: when eigendecomposition fails            |
|                                                          |
|  Hint 1   What must be true of the eigenvectors?         |
|  [Next hint]   [Short explanation]   [Book, p. 115]      |
|                                   [Close and try again]  |
+----------------------------------------------------------+
|  NEW QUESTION, BOOK CLOSED                               |
|  Give a 2 x 2 matrix that has no eigendecomposition.     |
|  Does it have an SVD?                                    |
+----------------------------------------------------------+
```

| Result | Message | Next |
|---|---|---|
| Passed | "Shown once. We'll check again on Saturday." | Retest in 2 days |
| Missed again | "Let's go one step back." | Easier example, or the prerequisite |
| Passed again a week later | "You still have this one." | Holding |
| Later retest missed | "This one slipped. That's what retests are for." | Repair, then a new question tomorrow |

## 7. Knowledge gaps and prerequisites

The app shows **one path**, not a map of everything.

```
+----------------------------------------------------------+
|  SVD may be hard because of an earlier gap               |
|                                                          |
|    Orthogonality     holding                             |
|         |                                                |
|    Eigenvectors      missed: what an eigenvalue means    |
|         |                                                |
|    SVD               waiting                             |
|                                                          |
|  Start with eigenvectors, about 15 minutes.              |
|  [Start there]                         [Try SVD anyway]  |
+----------------------------------------------------------+
```

It appears only when a prerequisite is a likely cause: after two misses, or when the prerequisite itself was missed. The wording stays tentative, because prerequisite links are our judgement.

**A concept page** answers one question: what have I shown?

```
+----------------------------------------------------------+
|  Orthogonal projection                                   |
|  Explain    Holding       also on an unfamiliar question |
|  Compute    Shown once    retest Saturday                |
|  Reason     Not tested                         [Try it]  |
|                                                          |
|  Needs: inner product      Leads to: least squares, PCA  |
|  Read: Book A, section 3.8     Other books (2)           |
|  Past answers (3)                                        |
+----------------------------------------------------------+
```

### The library

```
+----------------------------------------------------------+
|  LIBRARY                                  [Add a PDF]    |
|  Find a concept  [ projection                         ]  |
|                                                          |
|  Linear algebra                                          |
|    Book A, 1st ed.      primary          6 concepts      |
|    Book B, 4th ed.      supplementary    4 concepts      |
|    Lecture notes, 2026  supplementary    scan            |
|                                                          |
|  Statistics                                              |
|    Book A, 1st ed.      supplementary    2 concepts      |
+----------------------------------------------------------+
```

**Adding a PDF** asks for the title, edition and subject, and whether it is primary. The app fills in what the file says. Then it shows three pages: "Is this printed page 1?"

**Finding a concept** searches names and aliases, and lists every place you have linked:

```
+----------------------------------------------------------+
|  Orthogonal projection     also: projection onto a       |
|                            subspace                      |
|                                                          |
|  Book A, 1st ed.   section 3.8, p. 81    derives  [Open] |
|  Book B, 4th ed.   section 6.3, p. 211   proves   [Open] |
|                                                          |
|  These books use different symbols.            [Compare] |
|  Not linked: Lecture notes, 2026          [Add a place]  |
|                                                          |
|  Your progress is the same in every book.                |
+----------------------------------------------------------+
```

- Book names and pages here are examples.
- The screen says "Searches concept names, not the text of your books".
- While studying, only the first primary source is shown. Others sit behind "Other books".
- Switching books keeps the question, the draft answer and all progress.
- If no book is linked: "None of your books is linked to this yet. You can still study it."
- Removing a book says what goes and what stays: "2 links will be removed. Your 14 answers stay."

## 8. Three highlighting marks (second release)

Select text, then choose one. The menu has three options and nothing else.

```
+----------------------------------------------------------+
|  the projection is the closest point in U                |
|  =========================================  solid yellow |
|                                                          |
|  independent columns                                     |
|  - - - - - - - - - - ?            dashed magenta, with ? |
|                                                          |
|  [pencil] |  Show that P is symmetric.     blue side bar |
|                                                          |
|          [ Key ]    [ Stuck ? ]    [ Practise ]          |
+----------------------------------------------------------+
```

| Mark | Asks straight away | Later |
|---|---|---|
| **Key** | Nothing | One recall question at the end of the section |
| **Stuck** | "What is unclear?" (optional) | Offered as the next thing to repair. The student clears it |
| **Practise** | Nothing | Added to the plan as a closed-book task |

- No legend is needed, since the words are on the buttons.
- After five Key marks on one page, the app asks once: "Which of these matters most?" This can be turned off.
- Text the student marks becomes their own practice. It counts as evidence only when it matches a checked question.

**Test against the seven colours before building.** Give R0's students the same two pages and both systems. Keep three marks if most choose faster and can say afterwards what each mark was for. If most ask for a missing category, add a tag.

## Avoiding overload and discouragement

| Risk | Design response |
|---|---|
| Too many choices | One start button. Plans and lists are one click away |
| Too much text | Explanations under 80 words, then an example |
| Endless testing | At most 15 minutes of retests a day. The rest move |
| Constant failure | After two misses, an easier step. Sessions aim to end on something achievable |
| Long list of gaps | Show the next gap, with "and 4 others" |
| Progress looks small | Show an early answer beside a recent one |
| Anxiety before the date | Show the next step, and what was left out on purpose |

## States every screen needs

| Situation | What the student sees |
|---|---|
| No book added | Everything works except "Show in the book" |
| A different edition | It is added separately, with no links. "Do these three pages match?" before any suggested link is used |
| A scanned book | Opens and links normally. "This is a scan, so its text can't be searched" |
| Sources disagree | Both places, side by side, with your note. The app does not choose |
| PDF moved or missing | "I can't find this file", with a button to locate it |
| Content corrected | "We fixed an error in this question. Your answer from 4 January needs another look." |
| No unused question left | An older question, marked "You've seen this before" |
| Browser closed mid-answer | The draft returns |

## Size and accessibility

- Designed first for a laptop at 1366 × 768. At that width, the book and a question are never side by side.
- Keyboard for everything, visible focus, 200% text size, reduced motion.
- Our own mathematics is real text, so screen readers can use it. Book pages depend on the PDF.
- Release 1 has no timers. In release 2 they appear only in timed rounds, and can be hidden.
