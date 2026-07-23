#!/bin/bash
# ==============================================================================
# organizer.sh
# Archives the current grades.csv into an archive/ folder with a timestamp,
# resets grades.csv to a fresh empty file, and logs every run.
# ==============================================================================

SOURCE_FILE="grades.csv"
ARCHIVE_DIR="archive"
LOG_FILE="organizer.log"

# --- 1. Archive Directory ---
if [ ! -d "$ARCHIVE_DIR" ]; then
    mkdir "$ARCHIVE_DIR"
    echo "Created archive directory: $ARCHIVE_DIR"
fi

# --- 2. Make sure there is actually something to archive ---
if [ ! -f "$SOURCE_FILE" ]; then
    echo "Error: '$SOURCE_FILE' was not found. Nothing to archive."
    exit 1
fi

# --- 3. Timestamp Generation ---
TIMESTAMP=$(date +"%Y%m%d-%H%M%S")

# --- 4. The Archival Process ---
# Build the new filename, e.g. grades_20260722-143000.csv
ARCHIVED_NAME="grades_${TIMESTAMP}.csv"

# `mv` moves (and/or renames) a file. Here we move the file straight into
# the archive folder AND give it its new timestamped name in one step.
mv "$SOURCE_FILE" "$ARCHIVE_DIR/$ARCHIVED_NAME"

echo "Archived '$SOURCE_FILE' as '$ARCHIVE_DIR/$ARCHIVED_NAME'"

# --- 5. Workspace Reset ---
# `touch` creates a new, empty file if one doesn't already exist (or just
# updates its timestamp if it does). Since we just moved the old grades.csv
# away, this creates a brand new empty one ready for the next batch.
touch "$SOURCE_FILE"
echo "Created a fresh, empty $SOURCE_FILE"

# --- 6. Logging ---
# `>>` appends a line to the end of a file, creating the file first if it
# doesn't exist yet. (A single `>` would instead overwrite the whole file
# every time, which we do NOT want here since we're keeping a running log.)
echo "[$TIMESTAMP] Archived '$SOURCE_FILE' -> '$ARCHIVE_DIR/$ARCHIVED_NAME'" >> "$LOG_FILE"

echo "Logged this run to $LOG_FILE"


