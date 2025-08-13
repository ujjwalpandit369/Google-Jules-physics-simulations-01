import csv
import sys

def preview():
    """Prints a markdown preview of the first 10 rows of the CSV."""
    try:
        # The CSV fields can be very large, so we increase the limit.
        csv.field_size_limit(sys.maxsize)
    except OverflowError:
        # In some environments, sys.maxsize can be too large. Fallback to a large number.
        csv.field_size_limit(2**30)


    filepath = "configs/sim_list.csv"

    with open(filepath, "r", newline="", encoding="utf-8") as csvfile:
        reader = csv.reader(csvfile)

        try:
            header = next(reader)
        except StopIteration:
            print("CSV file is empty.")
            return

        # Choose a subset of columns for a readable preview
        preview_cols_indices = [0, 2, 3, 4, 15]  # id, title, template_type, short_desc, keywords
        preview_header = [header[i] for i in preview_cols_indices]

        # Build the Markdown table
        table = f"| {' | '.join(preview_header)} |\n"
        table += f"|{'|'.join(['---'] * len(preview_header))}|\n"

        for i, row in enumerate(reader):
            if i >= 10:
                break

            try:
                preview_row_values = [row[i] for i in preview_cols_indices]
                # Truncate the short_desc for display
                short_desc = preview_row_values[3]
                preview_row_values[3] = (short_desc[:60] + '...') if len(short_desc) > 63 else short_desc
                table += f"| {' | '.join(preview_row_values)} |\n"
            except IndexError:
                # Handle rows that might be shorter than expected
                print(f"Warning: Skipping malformed row {i+2}")
                continue

    print("File content verified. Here is a preview of the first 10 rows:\n")
    print(table)

if __name__ == "__main__":
    preview()
