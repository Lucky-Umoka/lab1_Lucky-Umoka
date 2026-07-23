# Lab 1: Grade Evaluator & Archiver

A Python + Bash project that validates a student's grades, calculates their
GPA and Pass/Fail status, flags formative assignments eligible for
resubmission, and archives the grade file with a timestamp and log.

## Files in this repository

| File | Purpose |
|---|---|
| `grade-evaluator.py` | Reads `grades.csv`, validates scores and weights, calculates GPA, decides Pass/Fail per category, and lists resubmission-eligible assignments. |
| `organizer.sh` | Archives the current `grades.csv` into `archive/` with a timestamped filename, resets `grades.csv` to empty, and logs the action to `organizer.log`. |
| `grades.csv` | The current grade data used as input. |
| `README.md` | This file. |

## Requirements

- Python 3
- A Unix-like shell ( Linux, macOS, or WSL on Windowsbash) 

## How to run the Python script

1. Make sure `grades.csv` is in the same folder as `grade-evaluator.py`.
2. Open a terminal in this folder.
3. Run:
   ```
   python3 grade-evaluator.py
   ```
4. When prompted, type the filename (e.g. `grades.csv`) and press Enter.
   - If the file doesn't exist or can't be read, the script prints an
     error and asks  it will keep re-asking until you either giveagain 
     it a valid file or type `quit` to exit.
5. Once a valid file is loaded, the script will:
   - Validate that every score is between 0 and 100.
   - Validate that weights total exactly 100 (60 Formative / 40 Summative).
   - Print the Final Grade and GPA (`GPA = (Final Grade / 100) * 5.0`).
   - Print each category's percentage and the overall PASSED/FAILED status
     (a pass 50% in **both** Formative and Summative).requires 
   - List any failed formative assignment( score below  that carry50% s) 
     the highest weight among the failed ones, as eligible for resubmission.

If the filename you type is missing or doesn't exist, the script prints an
error and re-prompts you instead of crashing (type `quit` at that prompt to
exit on purpose). Extra spaces around what you type are ignored, and the
filename is matched even if you get the capitalization wrong (e.g. typing
`GRADES.CSV` will still find `grades.csv`). If the file loads but is
completely empty, the script still prints a clear message instead of
crashing.

## How to run the Bash script

1. Open a terminal in this folder.
2. Make the script executable (only needed once):
   ```
   chmod +x organizer.sh
   ```
3. Run it:
   ```
   ./organizer.sh
   ```
4. It will:
   - Create an `archive/` folder if one doesn't already exist.
   - Rename the current `grades.csv` with a timestamp (e.g.
     `grades_20260722-101639.csv`) and move it into `archive/`.
   - Create a brand-new, empty `grades.csv` in the current folder.
   - Append a line to `organizer.log` recording the timestamp, original
     filename, and new archived filename.

Run it as many times as you  `organizer.log` keeps every entry fromlike 
every run, and `archive/` accumulates one timestamped file per run.

## GPA and Pass/Fail logic (worked example)

Using the provided `grades.csv`:

| Assignment | Group | Score | Weight |
|---|---|---|---|
| Quiz | Formative | 85 | 20 |
| Group Exercise | Formative | 40 | 20 |
| Functions and Debugging Lab | Formative | 45 | 20 |
| Midterm Project | Summative | 70 | 20 |
| Final Project | Summative | 60 | 20 |

- Final Grade = sum of (score  weight        100) for every row = **60.00 / 100**
- GPA = (60.00        100)  5.0 = **3.00 / 5.0**
 50%)passes (
 50%)passes (
- Overall status: **PASSED**
- Resubmission: "Group Exercise" (40%) and "Functions and Debugging Lab"
  (45%) both failed (<50%) and both share the highest weight (20) among
  the failed formative assignments, so **both** are flagged for
  resubmission.

## Notes

- Scores are read from the CSV as text and converted with `float()` before
  any comparison or math, since text comparison would treat `"9"` as
  "bigger" than `"100"`.
- Category pass/fail is judged against each category's **own** weight total
  (60 for Formative, 40 for  not against  since "50% in100 Summative) 
  each category" means 50% of that category's own points, not 50% overall.
- Resubmission eligibility looks only at the failed formative assignments'
  weights, and includes every assignment tied for the highest weight among
  them, not just one.


