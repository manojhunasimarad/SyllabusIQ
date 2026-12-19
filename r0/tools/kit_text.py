"""Wording, figures and styles for the printable R0 sheets. Used by build_kit.py."""

CSS = """
@page{size:A4;margin:16mm 17mm}
*{box-sizing:border-box}
body{font:11.5pt/1.5 "Segoe UI",Arial,sans-serif;color:#111;margin:0}
section{break-after:page}
section:last-child{break-after:auto}
header{display:flex;justify-content:space-between;border-bottom:1.5pt solid #111;padding-bottom:3pt;margin-bottom:10pt;font-size:14pt}
header span{font-size:9pt;color:#555;align-self:end}
footer{margin-top:10pt;font-size:8.5pt;color:#555}
h3{font-size:12pt;margin:13pt 0 3pt}
p{margin:5pt 0}
ul,ol{margin:4pt 0;padding-left:18pt}
li{margin:2.5pt 0}
.q{font-size:12.5pt}
.line{border-bottom:.6pt solid #999;height:24pt}
.card{border:.8pt solid #777;padding:4pt 9pt;margin:7pt 0;break-inside:avoid}
.ticks i{display:inline-block;width:10pt;height:10pt;border:.9pt solid #111;margin:0 5pt 0 12pt;vertical-align:-1pt}
.ticks{white-space:nowrap}
table.g{border-collapse:collapse;width:100%;margin:7pt 0}
table.g>tbody>tr>td,table.g>tbody>tr>th{border:.6pt solid #888;padding:4pt 6pt;text-align:left;vertical-align:top}
table.g tr{break-inside:avoid}
.m{display:inline-grid;vertical-align:middle;border-left:1.2pt solid #111;border-right:1.2pt solid #111;margin:2pt 3pt;line-height:1.25;text-align:center}
.m span{padding:0 5pt}
sup,sub{line-height:0;font-size:72%}
svg{display:block;margin:6pt auto}
.read{font-size:13pt;line-height:1.85}
.sw{display:inline-block;width:26pt;height:11pt;border:.6pt solid #555;vertical-align:-1pt;margin-right:6pt}
"""

ARROW = '<defs><marker id="a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8z"/></marker></defs>'
T = 'font-family="Segoe UI" font-size="13"'
FIGURES = {
    "projection": f'<svg width="390" height="150" role="img" aria-label="x, its projection p, and the leftover">{ARROW}<g stroke="#111" stroke-width="1.6" fill="none"><path d="M15 125H315"/><path d="M40 125L230 30" marker-end="url(#a)"/><path d="M40 125H228" stroke-width="3"/><path d="M230 32V125" stroke-dasharray="5 4"/><path d="M218 125V113H230"/></g><g {T}><text x="120" y="68">x</text><text x="135" y="143">p</text><text x="238" y="82">x − p, the leftover</text><text x="288" y="143">U</text><text x="26" y="143">0</text></g></svg>',
    "eigenvectors": f'<svg width="400" height="135" role="img" aria-label="An eigenvector stays on its line, another vector turns">{ARROW}<g stroke="#111" stroke-width="1.8" fill="none"><path d="M10 110L190 20" stroke="#aaa" stroke-width="1"/><path d="M30 100L80 75" stroke-width="4"/><path d="M30 100L168 31" marker-end="url(#a)"/><path d="M240 100L290 75" stroke-width="4"/><path d="M240 100L300 22" marker-end="url(#a)"/></g><g {T}><text x="52" y="106">v</text><text x="128" y="72">Av</text><text x="20" y="130">eigenvector: same line</text><text x="292" y="88">w</text><text x="306" y="30">Aw</text><text x="232" y="130">not an eigenvector: it turns</text></g></svg>',
    "svd": f'<svg width="420" height="150" role="img" aria-label="A circle becomes an ellipse">{ARROW}<g stroke="#111" stroke-width="1.6" fill="none"><circle cx="70" cy="70" r="32"/><path d="M70 70L98 55" marker-end="url(#a)"/><path d="M70 70L55 42" marker-end="url(#a)"/><path d="M135 70H185" marker-end="url(#a)"/><ellipse cx="290" cy="70" rx="80" ry="27" transform="rotate(-25 290 70)"/><path d="M290 70L361 37" marker-end="url(#a)"/><path d="M290 70L279 47" marker-end="url(#a)"/></g><g {T}><text x="102" y="50">v₁</text><text x="38" y="36">v₂</text><text x="155" y="62">A</text><text x="366" y="34">σ₁u₁</text><text x="240" y="50">σ₂u₂</text></g></svg>',
}

T3 = lambda *rows: "<table class=g>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</table>"
tick = lambda *n: '<span class="ticks">' + "".join(f"<i></i>{x}" for x in n) + "</span>"
blank = lambda n: '<div class="line"></div>' * n

REVIEW_FORM = {
    "intro": ('<section><header><b>Independent review: instructions</b><span>REV-0</span></header>'
              '<p>Thank you for checking this. The questions were written with AI. We need a person who did not write them to find mistakes.</p>'
              '<ol><li>Solve all ten questions on your own, from your own knowledge. It takes about an hour.</li>'
              '<li>Please don\'t use an AI tool. You may look up a definition, but note that you did.</li>'
              '<li>Vectors are columns of real numbers, and a·b is the ordinary dot product. Any correct method or notation is fine.</li>'
              '<li>If a question is unclear, or you think it has no correct answer, say so. That is exactly what we are looking for.</li>'
              '<li>Do not ask for the answers until you have finished.</li>'
              '<li>Afterwards, compare your answers with the prepared ones, together with the organiser.</li></ol>'
              '<p>You are checking the questions. Nobody is checking you.</p>'
              '<p>Reviewer code: RV1 &nbsp; Date: ____________ &nbsp; Start: ________ &nbsp; Finish: ________</p>'
              '<p>How well do you know linear algebra? ' + tick("passed a course", "use it regularly", "teach it") + '</p><footer>Your name is not needed on this form.</footer></section>'),
    "key": ('<section><header><b>Answers for the comparison</b><span>KEY-0</span></header>'
            '<p><b>Keep this away from the reviewer until all ten questions are finished.</b></p>'
            '<ol><li>Go through each question together.</li><li>If the answers differ, first ask whether both are valid.</li>'
            '<li>If you still disagree, check the book. Do not assume that the prepared answer is right.</li><li>Record the result on each page, then in the spreadsheet.</li></ol>'
            '<p><b>Serious</b> means a wrong answer, a false statement, a question with no clear answer, or a marking list that rejects a valid answer.</p>'
            '<h3>How the ten were chosen</h3><p>From each pack: both unfamiliar written questions, and one numeric question drawn by lot. The tenth was drawn by lot from the rest. A program made the draw, with a fixed seed (20261218), before anyone had reviewed the questions.</p>'
            '<table class=g><tr><th>Total</th><th>Number out of 10</th></tr><tr><td>Serious errors</td><td></td></tr><tr><td>Minor errors</td><td></td></tr><tr><td>Unclear questions</td><td></td></tr><tr><td>Valid answers the list would reject</td><td></td></tr></table></section>'),
}

PAGE_A = ["An average is one number that stands for a whole set of values. The mean and the median are two common choices.",
          "To find the mean, add up all the values and divide by how many there are. For the values 1, 2, 3, 4 and 5, the mean is 15 / 5 = 3.",
          "To find the median, sort the values and take the one in the middle. If there are two in the middle, take the number halfway between them.",
          "One extreme value can move the mean a long way, but it may not move the median at all. If the 5 above becomes 100, the mean becomes 22. The median is still 3.",
          "People who run websites often watch the median waiting time. A few very slow visits would otherwise hide what most visitors experience.",
          "In everyday speech, the word \"average\" can mean either of these, so it is worth asking which one is meant."]
PAGE_B = ["Spread describes how far apart a set of values lies. The range and the standard deviation are two common measures.",
          "To find the range, subtract the smallest value from the largest. For the values 1, 2, 3, 4 and 5, the range is 5 − 1 = 4.",
          "To find the standard deviation, take the distance of each value from the mean and square it. Average these squares, and take the square root.",
          "The range depends on only two values, so it can hide a lot. The sets 0, 5, 5, 10 and 0, 0, 10, 10 both have a range of 10, but the second has the larger standard deviation.",
          "Factories watch the spread of a part's size as well as its mean. Parts that are right on average may still not fit if they vary too much.",
          "Some books divide by one less than the number of values when they work with a sample. Here we divide by the number of values."]
reading = lambda p: '<div class="read">' + "".join(f"<p>{x}</p>" for x in p) + "</div>"
KEY3 = T3(("<b>Key</b><br>yellow highlighter", "An idea you want to remember"), ("<b>Stuck</b><br>wavy pen line, with a ?", "Something you do not understand yet"), ("<b>Practise</b><br>pen line in the margin", "Something you want to try doing yourself"))
SW = lambda c: f'<span class="sw" style="background:{c}"></span>'
KEY7 = T3((SW("#9fe0a0") + "Green", "Core idea"), (SW("#9cc8ff") + "Blue", "Mathematics, such as an equation or a calculation"), (SW("#fff07a") + "Yellow", "Likely to matter in an interview"), (SW("#cfaef2") + "Purple", "Advanced point, limit or special case"),
          (SW("#ffc27a") + "Orange", "Practical use"), (SW("#cfcfcf") + "Grey", "Extra or background information"), (SW("#ff9c9c") + "Red", "Something you do not understand yet"))
TASK = "<p>Read the page as if you had to explain it to a friend tomorrow. Mark whatever you think is worth marking. You do not have to use every mark. Take about three minutes.</p>"

MARK_TABLE = "<table class=g><tr><th>Mark number</th><th>What did this mark mean?</th><th>Right?</th></tr>" + "".join(f"<tr><td>{n}</td><td>&nbsp;</td><td></td></tr>" for n in range(1, 6)) + "</table>"

GENERAL = {
    "1_facilitator_guide": ("Facilitator guide", [
        ("GUIDE-1", "Facilitator guide: before the session",
         "<p>You play the part of the app. You hand over one sheet at a time, and you watch. You are testing the method, not the student.</p>"
         "<h3>Do not start until</h3><ul><li>The pack has been checked by a person, and the footer on its sheets no longer says DRAFT.</li><li>The independent review is done, and its serious errors are corrected.</li><li>You have tried one full session on yourself.</li></ul>"
         "<h3>Bring</h3><ul><li>One set of student sheets for that pack, single-sided, sorted by code.</li><li>The marks sheets, seven highlighters, pens and blank paper.</li><li>A timer and one observation sheet.</li><li>The book, open on your laptop. <b>Do not print, copy or send pages of it.</b> Its notice allows personal use only and forbids redistribution.</li></ul>"
         "<h3>Who gets what</h3>" + T3(("<b>Student</b>", "<b>Topic</b>", "<b>Marks: first</b>", "<b>Marks: second</b>"), ("S1", "Projection", "Three, page A", "Seven, page B"), ("S2", "Eigenvectors", "Seven, page A", "Three, page B"), ("S3", "SVD", "Three, page B", "Seven, page A"), ("S4", "Projection", "Seven, page B", "Three, page A"), ("S5", "Eigenvectors", "Three, page A", "Seven, page B")) +
         "<p>S3 should already have met eigenvectors. Across the group, you need at least one student who is new to their topic, and one who has studied it. Everyone must be 18 or older.</p>", ""),
        ("GUIDE-2", "Facilitator guide: the session, about 60 minutes",
         T3(("<b>Time</b>", "<b>What you do</b>"),
            ("0 to 5", "Go through the information sheet. Get consent. Ask them to say what they are thinking as they work."),
            ("5 to 10", "Give <b>S1</b>. Take it back without comment, and mark it privately on sheet <b>PLACE</b>, the first page of the student set. Only \"yes\" counts as met."),
            ("", "<b>\"Don't know\", or no line met:</b> first learning. <b>Some lines met:</b> revision. <b>Every line met:</b> give <b>S1b</b> and mark it on PLACE. If every S1b line is met, note \"solid\" and use the revision sheets. Otherwise, revision. Do not ask which they would prefer."),
            ("10 to 40", "<b>First learning:</b> F1, F2, F3, F4, F5, F6, F7. If a line was \"no\" or \"partly\", F8. Then F9 and F10.<br><b>Revision, or solid then revision:</b> R1, R2. If a line was \"no\" or \"partly\", R3. Then R4 and R5."),
            ("", "<b>Count only questions the student has not seen before:</b> F9, or R1 and R4, and later the retest. S1 and S1b only choose the path. F6 repeats S1, so it is practice and is not counted."),
            ("", "Stop at 40 minutes, wherever they are, and note the last sheet. If they finish early, use C1 and C2."),
            ("40 to 50", "Marks comparison. Follow the sheet called \"Marks: for you\"."),
            ("50 to 60", "Show sheet \"What happens next\", then ask the closing questions. Agree a time for the short visit two or three days later.")) +
         "<h3>When something goes wrong</h3><ul>"
         "<li><b>Stuck for two minutes:</b> say, \"What are you trying to work out?\" If that does not help, give the hint from F8 or R3. Note it as help.</li>"
         "<li><b>Both the first answer and the second question are missed,</b> or an earlier idea is clearly missing: give P1, then P2. Let them choose what to do next.</li>"
         "<li><b>They mark \"I think my answer is also right\":</b> do not argue. Note \"needs review\" and look at it afterwards.</li>"
         "<li><b>They find a mistake in the content:</b> thank them, stop using that question, and correct it before the next student.</li>"
         "<li><b>They are upset or tired:</b> stop. Offer to end there.</li></ul>", ""),
        ("GUIDE-3", "Facilitator guide: rules, and the retest",
         "<h3>Say</h3><ul><li>\"I'm testing the sheets, not you.\"</li><li>\"What are you looking at now?\"</li><li>\"What did you expect to happen?\"</li></ul>"
         "<h3>Do not</h3><ul><li>Explain the mathematics, unless the rules above say so.</li><li>Defend the design, or say what you hope to find.</li><li>Nod or frown at an answer.</li><li>Change the order of the sheets between students. If you must, write down why.</li></ul>"
         "<h3>The retest, two or three days later, about 15 minutes</h3><ol><li>Invite them once. Do not chase. Coming back is one of the things you are measuring.</li>"
         "<li>First learning gets <b>T-F1</b>. Revision, and solid then revision, get <b>T-R1</b>. No notes, no help.</li><li>Give sheet 2, and let them mark their answer.</li>"
         "<li>Before looking at their marks, fill in sheet 3 yourself. Then compare.</li><li>Ask, \"Without looking, can you tell me how this way of studying works?\"</li></ol>"
         "<p>The retest question has not been shown before. Sheet 3 lists the ideas it needs, and says whether the session showed them. <b>If it did, record the result as retention. If not, record it as new-problem application.</b> Report the two separately, and never add them together. Results from three to five people, with nothing to compare them with, cannot show that the method improves learning.</p>"
         "<h3>Straight after each session</h3><ul><li>Finish your notes within 15 minutes, while you remember.</li><li>Write what happened first. Keep what you think it means separate.</li><li>Copy the numbers into the spreadsheet.</li><li>Put the sheets away. They carry a code and no name.</li></ul>", ""),
    ]),
    "2_student_information_and_consent": ("Student information and consent", [
        ("INFO", "About this session",
         "<p>I am testing a new way of studying mathematics, on paper. You would help me find out what works and what doesn't.</p>"
         "<h3>What will happen</h3><ul><li>One session of about an hour. You will answer some questions, check your own answers, and try marking up two short pages.</li><li>A visit of about 15 minutes, two or three days later, with one more question. You can say no to that.</li></ul>"
         "<h3>How to take part</h3><ul><li>Say what you are thinking as you work.</li><li>\"I don't know\" is a useful answer.</li><li>Mark your own answers honestly. Nobody is giving you a grade.</li><li>If something is confusing or pointless, say so. That helps the most.</li></ul>"
         "<h3>Good to know</h3><ul><li>The study material was written with AI and then checked by a person. It may still contain mistakes.</li><li>I can't promise that this will help you learn.</li><li>You may stop at any time, without giving a reason.</li><li>Taking part, or not, has no effect on your marks or on anything else.</li></ul>", "Keep this page."),
        ("CONSENT", "Your information, and your consent",
         "<h3>What I write down</h3><ul><li>Your answers, how you marked them, how long things took, and what you said about the sheets.</li><li>Whether you have studied the topic before.</li></ul>"
         "<h3>What I don't collect</h3><ul><li>Your name, contact details or student number on any sheet. You get a code, such as S1.</li><li>Photos, sound or video.</li></ul>"
         "<h3>What happens to it</h3><ul><li>The sheets stay with me, and my notes stay on my laptop.</li><li>Until your second visit, I keep one separate note that links your name to your code. I destroy it straight after that visit, or after one week if you don't come.</li>"
         "<li>Until then, you can ask me to delete everything. Afterwards, I can't tell which sheets are yours.</li><li>I destroy the sheets within 60 days of your last visit. I keep a short summary that identifies nobody.</li></ul>"
         "<h3>Use of an online AI service</h3><p>I use an online AI assistant (Claude) to help review the results. If you agree below, I may give it your scores, times and short notes in my own words, under your code. I will not give it your name, your sheets or your written answers. You can take part without agreeing to this.</p>"
         "<h3>Please tick</h3>" + T3((tick("I am 18 or older."),), (tick("I have read this, and my questions were answered."),), (tick("I agree to take part. I know I can stop at any time."),), (tick("<b>Optional:</b> scores, times and short notes about my session may be given to the online AI service."),)) +
         "<p>Code: ______ &nbsp; Date: ____________ &nbsp; Initials: ______</p>", "Keep signed consent pages apart from the answer sheets."),
    ]),
    "3_session_observation": ("Observation sheets", [
        ("OBS-1", "Session observation",
         "<p>Student code: ______ &nbsp; Date: ____________ &nbsp; Topic: ________________</p><p>Studied it before? " + tick("no", "a little", "yes") + "</p><p>Path given: " + tick("first learning", "revision", "solid, then revision") + "</p>"
         "<p>Start: ________ &nbsp; Finish: ________ &nbsp; Last sheet reached: ________</p>"
         "<table class=g><tr><th>Sheet</th><th>Min.</th><th>What happened (what they did or said)</th><th>Helped?</th></tr>" + "<tr><td>&nbsp;</td><td></td><td></td><td></td></tr>" * 12 + "</table>"
         "<h3>Counts</h3>" + T3(("Finished the path without help?", tick("yes", "no")), ("Times I helped", ""), ("Placement S1: lines met (chooses the path only)", "____ of ____"), ("S1b, if given: lines met (chooses the path only)", "____ of ____"), ("Unseen questions, F9, or R1 and R4: lines met (these count)", "____ of ____"), ("Used \"my answer is also right\"", tick("yes", "no")), ("Lines where I would have marked differently", "____ of ____"), ("Needed \"one step back\"", tick("yes", "no"))), ""),
        ("OBS-2", "Closing questions",
         "<p>Ask these in order. Write their words, not your opinion of them.</p>"
         "<p class=q>1. What was confusing?</p>" + blank(3) + "<p class=q>2. What felt like a waste of time?</p>" + blank(3) +
         "<p class=q>3. Look at \"What happens next\". What would you do first tomorrow, and why?</p>" + blank(2) +
         "<p class=q>4. In your own words, how does this way of studying work?</p>" + blank(3) +
         "<p>Did they mention (tick after they finish)? " + tick("trying first", "checking it themselves", "fixing a gap", "being asked again later") + "</p>"
         "<p class=q>5. Would you use this for your next topic? " + tick("yes", "maybe", "no") + "</p><p>Why? Ask for one specific reason.</p>" + blank(2) +
         "<h3>My interpretation (keep it separate from what happened)</h3>" + blank(3), ""),
        ("OBS-3", "Second visit",
         "<p>Student code: ______ &nbsp; Invited on: ____________ &nbsp; Came? " + tick("yes", "no") + " &nbsp; Days since the session: ____</p>"
         + T3(("Retest type, from sheet 3", tick("retention", "new-problem application")), ("Lines met, marked by the student", "____ of ____"), ("Lines met, marked by me", "____ of ____"), ("Lines where we agreed", "____ of ____"), ("Minutes", ""), ("Had they studied the topic in between?", tick("yes", "no"))) +
         "<p class=q>\"Without looking, how does this way of studying work?\"</p>" + blank(3) + "<p class=q>\"Has your view of it changed?\"</p>" + blank(3), ""),
    ]),
    "4_marks_comparison": ("Marks comparison", [
        ("MARKS-0", "Marks: for you",
         "<ol><li>Look up the student's order in the facilitator guide.</li><li>Give the first key and the first page. Read the task aloud. Start the timer.</li><li>Stop after four minutes at most. Note the time.</li><li>Repeat with the second key and page.</li>"
         "<li>Take both keys away. On each page, choose five marks, spread over different kinds if you can. Number them 1 to 5.</li><li>Ask what each one meant. \"It looked important\" is not enough. They should name the kind of mark.</li><li>Ask the questions at the bottom.</li></ol>"
         "<table class=g><tr><th></th><th>Three marks</th><th>Seven colours</th></tr><tr><td>Page (A or B), and first or second</td><td></td><td></td></tr><tr><td>Time, in seconds</td><td></td><td></td></tr><tr><td>Number of marks made</td><td></td><td></td></tr><tr><td>Number of different kinds used</td><td></td><td></td></tr><tr><td>Times they looked back at the key</td><td></td><td></td></tr><tr><td>Meanings remembered, out of 5</td><td></td><td></td></tr></table>"
         "<p>If they made fewer than five marks, write it as \"3 of 4\".</p>"
         "<p class=q>Which would you rather use for a whole chapter? " + tick("three", "seven", "neither") + "</p><p>Why?</p>" + blank(2) + "<p class=q>Was there something you wanted to mark, but couldn't?</p>" + blank(2) + "<p>Student code: ______</p>", "With three kinds, guessing is right more often than with seven. Keep that in mind when you compare the scores."),
        ("MARKS-3", "Key: three marks", TASK + KEY3, "Use the pens and the yellow highlighter."),
        ("MARKS-7", "Key: seven colours", TASK + KEY7, "Use the seven highlighters. A pencil is fine for grey."),
        ("PAGE-A", "Averages", reading(PAGE_A), "Written for this trial. Page A."),
        ("PAGE-B", "Spread", reading(PAGE_B), "Written for this trial. Page B."),
        ("RECALL", "What did your marks mean?", "<p>Please don't look at the key.</p><h3>First page</h3>" + MARK_TABLE + "<h3>Second page</h3>" + MARK_TABLE, ""),
    ]),
    "5_what_happens_next": ("What happens next", [
        ("NEXT", "What happens next (an example)",
         "<p>This page is an example. It shows what the study tool might tell you after a session.</p>"
         "<div class=card><h3>Today you showed</h3><p>You can explain this topic without help.</p><h3>Not tested yet</h3><p>Computing it. Proving it.</p></div>"
         "<div class=card><h3>Thursday, about 35 minutes</h3><p><b>First:</b> one quick question from Tuesday (5 min)</p><p><b>Then:</b> eigenvectors, new (30 min), because SVD depends on it</p><p>Left out this week, on purpose: 2 topics</p></div>"
         "<div class=card><h3>SVD may be hard because of an earlier gap</h3><p>Orthogonal vectors: fine</p><p>Eigenvectors: you missed what an eigenvalue means</p><p>SVD: waiting</p><p>" + tick("Start with eigenvectors, about 15 minutes", "Try SVD anyway") + "</p></div>", "Example only. These are not your results."),
    ]),
}
