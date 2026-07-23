import csv
import sys
import os


def load_csv_data():
    """
    Prompts the user for a filename, checks if it exists,
    and extracts all fields into a list of dictionaries.
    It keeps re-asking on a bad filename instead of quitting,
    until the user either gives a valid file or types 'quit'
    to exit on purpose.
    """


    while True:
        filename = input(
            "Enter the name of the CSV file to process (e.g., grades.csv), "
            "or type 'quit' to exit: ")

        # Cleaning up whatever the user types.
        filename = filename.strip().lower()

        # Giving the user a deliberate way to break out of the loop.
        if filename == 'quit':
            print("Exiting program.")
            sys.exit(0)

        if not os.path.exists(filename):
            # The exact name still wasn't found - but the real file on disk
            # might have capital letters in it (e.g. "Grades.CSV"), which
            # .lower() alone can't fix, since it can't rename the actual
            # file. So we check every file actually sitting in this folder
            # and see if any of them matches once IT is lowercased too.
            matched_filename = None
            for existing_name in os.listdir('.'):
                if existing_name.lower() == filename:
                    matched_filename = existing_name
                    break  # stop looking, we already found our match

            if matched_filename is not None:
                print("Note: using '{}' (matched ignoring capitalization).".format(matched_filename))
                filename = matched_filename
            else:
                # Still no match even ignoring case - genuinely doesn't exist.
                print("Error: The file '{}' was not found. Please try again.".format(filename))
                continue  # jump back to the top of the while loop, ask again

        assignments = []

        try:
            with open(filename, mode='r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    # Convert numeric fields to floats for calculations
                    assignments.append({
                        'assignment': row['assignment'],
                        'group': row['group'],
                        'score': float(row['score']),
                        'weight': float(row['weight'])
                    })
            return assignments
        except Exception as e:
            # Something went wrong while actually reading/parsing the file
            # (e.g. a corrupted row) - retry instead of crashing.
            print("An error occurred while reading the file: {}. Please try again.".format(e))
            continue


def evaluate_grades(data):
    """
    'data' is a list of dictionaries containing the assignment records.
    """
    print("\n--- Processing Grades ---")

    # --- Edge case: an empty file (e.g. right after organizer.sh resets it) ---
    # csv.DictReader on a file with no data rows (or no file content at all)
    # simply returns zero rows, so 'data' would be an empty list here. We
    # check for that FIRST so nothing below tries to divide by zero.
    if len(data) == 0:
        print("No assignment data found. Nothing to evaluate.")
        return

    # ------------------------------------------------------------------
    # a) Check if all scores are percentage based (0-100)
    # ------------------------------------------------------------------
    all_scores_valid = True
    for assignment in data:
        if assignment['score'] < 0 or assignment['score'] > 100:
            print("Grade Validation FAILED: '{}' has an out-of-range score of {}.".format(
                assignment['assignment'], assignment['score']))
            all_scores_valid = False

    if not all_scores_valid:
        print("\nOne or more scores are outside the valid 0-100 range. "
              "Please fix the data before grades can be evaluated.")
        return

    print("Grade Validation: All scores are within the 0-100 range.")

    # ------------------------------------------------------------------
    # b) Validate total weights (Total=100, Summative=40, Formative=60)
    # ------------------------------------------------------------------
    total_weight = 0
    formative_weight = 0
    summative_weight = 0

    for assignment in data:
        total_weight += assignment['weight']
        if assignment['group'] == 'Formative':
            formative_weight += assignment['weight']
        elif assignment['group'] == 'Summative':
            summative_weight += assignment['weight']

    weights_valid = True

    if total_weight != 100:
        print("Weight Validation FAILED: Total weight is {}, expected 100.".format(total_weight))
        weights_valid = False

    if formative_weight != 60:
        print("Weight Validation FAILED: Formative weight is {}, expected 60.".format(formative_weight))
        weights_valid = False

    if summative_weight != 40:
        print("Weight Validation FAILED: Summative weight is {}, expected 40.".format(summative_weight))
        weights_valid = False

    if not weights_valid:
        print("\nWeights do not match the required structure. "
              "Grades cannot be reliably calculated until this is corrected.")
        return

    print("Weight Validation: Total = {}, Formative = {}, Summative = {} (all correct).".format(
        total_weight, formative_weight, summative_weight))

    # ------------------------------------------------------------------
    # c) Calculate the Final Grade and GPA
    # ------------------------------------------------------------------
    # Each assignment contributes (score * weight / 100) points toward the
    # 100-point Final Grade. Adding all of those up gives the Final Grade
    # directly, since all the weights together sum to 100.
    final_grade = 0
    formative_points = 0
    summative_points = 0

    for assignment in data:
        weighted_points = (assignment['score'] * assignment['weight']) / 100
        final_grade += weighted_points

        if assignment['group'] == 'Formative':
            formative_points += weighted_points
        elif assignment['group'] == 'Summative':
            summative_points += weighted_points

    gpa = (final_grade / 100) * 5.0

    print("\nFinal Grade: {:.2f} / 100".format(final_grade))
    print("GPA: {:.2f} / 5.0".format(gpa))

    # ------------------------------------------------------------------
    # d) Determine Pass/Fail status (>= 50% in BOTH categories)
    # ------------------------------------------------------------------
    # Each category's percentage is its earned points divided by its own
    # weight (60 for Formative, 40 for Summative), not out of 100 - this
    # is what "50% in EACH category" means, as opposed to 50% overall.
    formative_percentage = (formative_points / formative_weight) * 100
    summative_percentage = (summative_points / summative_weight) * 100

    print("Formative category: {:.2f}%".format(formative_percentage))
    print("Summative category: {:.2f}%".format(summative_percentage))

    passed = formative_percentage >= 50 and summative_percentage >= 50

    # ------------------------------------------------------------------
    # e) Check for failed formative assignments (< 50%) and determine
    #    which one(s) have the highest weight for resubmission.
    # ------------------------------------------------------------------
    failed_formatives = []
    for assignment in data:
        if assignment['group'] == 'Formative' and assignment['score'] < 50:
            failed_formatives.append(assignment)

    resubmission_list = []
    if len(failed_formatives) > 0:
        # Find the highest weight among the failed formative assignments by hand.
        highest_weight = failed_formatives[0]['weight']
        for assignment in failed_formatives[1:]:
            if assignment['weight'] > highest_weight:
                highest_weight = assignment['weight']

        # Now collect EVERY failed formative assignment that shares that
        # highest weight, so ties are all included.
        for assignment in failed_formatives:
            if assignment['weight'] == highest_weight:
                resubmission_list.append(assignment)

    # ------------------------------------------------------------------
    # f) Print the final decision (PASSED / FAILED) and resubmission options
    # ------------------------------------------------------------------
    print("\n--- Final Decision ---")
    if passed:
        print("Status: PASSED")
    else:
        print("Status: FAILED")

    if len(resubmission_list) > 0:
        print("\nResubmission Eligibility (highest-weight failed formative assignment(s)):")
        for assignment in resubmission_list:
            print("- {} (score: {}, weight: {})".format(
                assignment['assignment'], assignment['score'], assignment['weight']))
    else:
        print("\nNo formative assignments require resubmission.")


if __name__ == "__main__":
    # 1. Load the data
    course_data = load_csv_data()

    # 2. Process the features
    evaluate_grades(course_data)


