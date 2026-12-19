"""Creates the empty R0 recording spreadsheet. This is not part of any application.

Run from the project folder:  python -X utf8 r0/tools/make_spreadsheet.py
It refuses to overwrite an existing file, because that file may hold results.
"""
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

OUT = Path(__file__).resolve().parents[1] / "R0_recording_sheet.xlsx"
HEAD, INPUT = PatternFill("solid", fgColor="D9E2EC"), PatternFill("solid", fgColor="FFF9E5")
wb = Workbook()


def sheet(name, note, heads, rows, widths, lists=None):
    ws = wb.create_sheet(name)
    ws["A1"], ws["A1"].font = note, Font(italic=True)
    for c, h in enumerate(heads, 1):
        cell = ws.cell(3, c, h)
        cell.font, cell.fill, cell.alignment = Font(bold=True), HEAD, Alignment(wrap_text=True, vertical="top")
        ws.column_dimensions[cell.column_letter].width = widths[c - 1]
    for r, row in enumerate(rows, 4):
        for c in range(1, len(heads) + 1):
            v = row[c - 1] if c <= len(row) else None
            cell = ws.cell(r, c, v)
            cell.alignment = Alignment(wrap_text=True, vertical="top")
            if v is None:
                cell.fill = INPUT
    for col, options in (lists or {}).items():
        dv = DataValidation(type="list", formula1=f'"{options}"', allow_blank=True)
        ws.add_data_validation(dv)
        dv.add(f"{col}4:{col}{3 + len(rows)}")
    ws.freeze_panes = "B4"
    return ws


packs, students = ["projection", "eigenvectors", "svd"], ["S1", "S2", "S3", "S4", "S5"]
sheet("1 Checking", "Minutes a person spent checking each pack, without breaks. Minutes are whole numbers.",
      ["Pack", "Checked by", "Date", "Minutes: solving", "Minutes: facts, hints, lesson", "Minutes: book", "Minutes: corrections", "Total minutes", "Serious errors", "Minor errors", "Marked checked in the pack file?"],
      [[p, None, None, None, None, None, None, f'=IF(COUNT(D{r}:G{r})=0,"",SUM(D{r}:G{r}))'] for r, p in enumerate(packs, 4)],
      [16, 14, 12, 12, 16, 12, 14, 12, 12, 12, 16], {"K": "yes,no"})
sheet("2 Errors", "One line for each error, whoever found it.", ["Number", "Pack", "Question or fact ID", "Found by", "What is wrong", "Severity", "Corrected?"],
      [[n] for n in range(1, 31)], [9, 14, 26, 16, 50, 12, 12], {"B": "projection,eigenvectors,svd", "D": "program,owner,reviewer,student", "F": "serious,minor", "G": "yes,no"})
sheet("3 Reviewer", "The reviewer solves all ten before seeing any answer.", ["Question", "Minutes", "Clear?", "Agrees with the pack?", "If not, who was right?", "List rejects a valid answer?", "Error", "Note"],
      [[n] for n in range(1, 11)], [10, 10, 10, 14, 16, 16, 12, 50], {"C": "yes,no", "D": "yes,no", "E": "reviewer,pack,both", "F": "yes,no", "G": "none,minor,serious"})
topics = ["projection", "eigenvectors", "svd", "projection", "eigenvectors"]
sheet("4 Sessions", "Codes only, no names. Short notes in your own words. Placement (S1, S1b) only chooses the path; count only the unseen questions.", ["Student", "Topic", "Date", "Studied before?", "Path", "Session minutes", "Finished without help?", "Times helped", "Placement S1: lines met", "Placement S1: lines in total", "Unseen questions (F9, or R1 and R4): lines met", "Unseen questions: lines in total", "Said \"also right\"?", "Would use again?", "Reason, in short", "AI sharing agreed?", "S1b, if given: lines met, e.g. 3 of 3"],
      [[s, t] for s, t in zip(students, topics)], [10, 14, 12, 12, 16, 11, 14, 10, 12, 12, 16, 14, 12, 12, 40, 12, 16],
      {"D": "no,a little,yes", "E": "first learning,revision,solid then revision", "G": "yes,no", "M": "yes,no", "N": "yes,maybe,no", "P": "yes,no"})
sheet("5 Retest", "Two or three days after the session. Mark it yourself before looking at the student's marks. Report retention and new-problem results separately.", ["Student", "Invited", "Came?", "Days since session", "Lines met: student's marks", "Lines met: your marks", "Lines in total", "Lines agreed", "Minutes", "Studied in between?", "Path", "Retest type, from sheet 3"],
      [[s] for s in students], [10, 12, 10, 12, 14, 14, 10, 10, 10, 14, 16, 20], {"C": "yes,no", "J": "yes,no", "K": "first learning,revision,solid then revision", "L": "retention,new-problem application"})
sheet("6 Marks", "Meanings remembered is out of five, or fewer if they made fewer marks.", ["Student", "Three: page", "Three: first or second", "Three: seconds", "Three: remembered", "Three: out of", "Seven: page", "Seven: first or second", "Seven: seconds", "Seven: remembered", "Seven: out of", "Preferred", "Reason, in short"],
      [["S1", "A", "first", None, None, None, "B", "second"], ["S2", "B", "second", None, None, None, "A", "first"], ["S3", "B", "first", None, None, None, "A", "second"], ["S4", "A", "second", None, None, None, "B", "first"], ["S5", "A", "first", None, None, None, "B", "second"]],
      [10, 10, 12, 10, 13, 10, 10, 12, 10, 13, 10, 12, 40], {"L": "three,seven,neither"})
n = '"not yet"'
ws = sheet("Summary", "Filled in by formulas. \"not yet\" means that nothing has been recorded. The decision rule is in FINAL_VALIDATION_PLAN.md.", ["Measure", "Result", "Out of", "Continue if"], [
    ["Serious errors in the reviewer's ten questions", f'=IF(COUNTA(\'3 Reviewer\'!G4:G13)<10,{n},COUNTIF(\'3 Reviewer\'!G4:G13,"serious"))', 10, "0"],
    ["Checking time for the third pack, in minutes", f'=IF(\'1 Checking\'!H6="",{n},\'1 Checking\'!H6)', "", "120 or less"],
    ["Students who finished a path without help", f'=IF(COUNTA(\'4 Sessions\'!G4:G8)=0,{n},COUNTIF(\'4 Sessions\'!G4:G8,"yes"))', "=COUNTA('4 Sessions'!G4:G8)", "All, or all but one"],
    ["Students who came back", f'=IF(COUNTA(\'5 Retest\'!C4:C8)=0,{n},COUNTIF(\'5 Retest\'!C4:C8,"yes"))', "=COUNTA('5 Retest'!C4:C8)", "All, or all but one"],
    ["Students who would use it for their next topic", f'=IF(COUNTA(\'4 Sessions\'!N4:N8)=0,{n},COUNTIF(\'4 Sessions\'!N4:N8,"yes"))', "=COUNTA('4 Sessions'!N4:N8)", "Most, with a specific reason"],
    ["Total checking time, in minutes", f'=IF(COUNT(\'1 Checking\'!H4:H6)=0,{n},SUM(\'1 Checking\'!H4:H6))', "", "For information"],
    ["Retest lines where you and the student agreed", f'=IF(COUNT(\'5 Retest\'!H4:H8)=0,{n},SUM(\'5 Retest\'!H4:H8))', "=SUM('5 Retest'!G4:G8)", "For information"],
    ["Students who preferred three marks", f'=IF(COUNTA(\'6 Marks\'!L4:L8)=0,{n},COUNTIF(\'6 Marks\'!L4:L8,"three"))', "=COUNTA('6 Marks'!L4:L8)", "Not part of the decision"],
    ["Students who preferred seven colours", f'=IF(COUNTA(\'6 Marks\'!L4:L8)=0,{n},COUNTIF(\'6 Marks\'!L4:L8,"seven"))', "=COUNTA('6 Marks'!L4:L8)", "Not part of the decision"],
], [52, 14, 10, 30])
del wb["Sheet"]
wb.move_sheet(ws, -6)
wb.active = 0
if OUT.exists():
    raise SystemExit(f"{OUT.name} already exists. Nothing was changed.")
wb.save(OUT)
print("created", OUT.name)
