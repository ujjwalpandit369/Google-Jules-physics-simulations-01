import csv
import json
import argparse
import os
import re
import sys

def render_template(template_str, context):
    """A simple template renderer that replaces {{key}}."""
    for key, value in context.items():
        placeholder = "{{" + key + "}}"
        # Ensure value is a string for replacement
        str_value = str(value)
        template_str = template_str.replace(placeholder, str_value)
    return template_str

def get_beginners_guide(long_desc_md):
    """Extracts the first two paragraphs for the beginner's guide."""
    # Split by two or more newlines to get paragraphs
    paragraphs = re.split(r'\n\n+', long_desc_md.strip())
    guide_paragraphs = paragraphs[:2]
    # Convert basic markdown to HTML
    html = ''
    for p_text in guide_paragraphs:
        # Replace markdown headers with h3, otherwise wrap in <p>
        if p_text.startswith('###'):
            html += re.sub(r'^###\s*(.*)', r'<h3>\1</h3>', p_text)
        else:
            html += f'<p>{p_text.replace("\n", "<br>")}</p>'
    return html

def main():
    parser = argparse.ArgumentParser(description="Generate simulation HTML files from a CSV config.")
    parser.add_argument('--csv', default='configs/sim_list.csv', help="Path to the input CSV file.")
    parser.add_argument('--out', default='output', help="Directory for generated HTML files.")
    parser.add_argument('--site-dir', default='site', help="Directory for the main index.html.")
    parser.add_argument('--template-dir', default='template', help="Directory containing HTML templates.")
    parser.add_argument('--limit', type=int, default=3, help="Number of HTML files to generate.")
    parser.add_argument('--start', type=int, default=1, help="1-based row index to start generation from.")

    args = parser.parse_args()

    # Ensure output directories exist
    os.makedirs(args.out, exist_ok=True)
    os.makedirs(args.site_dir, exist_ok=True)

    # The CSV is large, so increase the field size limit
    try:
        csv.field_size_limit(sys.maxsize)
    except OverflowError:
        csv.field_size_limit(2**30)

    try:
        with open(args.csv, 'r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
    except FileNotFoundError:
        print(f"Error: CSV file not found at {args.csv}")
        return
    except Exception as e:
        print(f"Error reading CSV: {e}")
        return

    # Process a slice of rows
    start_index = max(0, args.start - 1)
    end_index = min(len(rows), start_index + args.limit)
    rows_to_process = rows[start_index:end_index]

    if not rows_to_process:
        print("No rows to process. Check --start and --limit values.")
        return

    generated_files = []
    print(f"Generating {len(rows_to_process)} HTML files...")

    # Load base template once
    try:
        with open(os.path.join(args.template_dir, 'template_base.html'), 'r', encoding='utf-8') as f:
            base_html = f.read()
    except FileNotFoundError:
        print(f"Error: Base template not found at {os.path.join(args.template_dir, 'template_base.html')}")
        return

    for row in rows_to_process:
        template_type = row.get('template_type')
        if not template_type:
            print(f"Warning: Skipping row with ID {row.get('id')} due to missing template_type.")
            continue

        specific_template_path = os.path.join(args.template_dir, f'template_{template_type}.html')
        try:
            with open(specific_template_path, 'r', encoding='utf-8') as f:
                specific_html = f.read()
        except FileNotFoundError:
            print(f"Warning: Template for type '{template_type}' not found at {specific_template_path}. Skipping row {row.get('id')}.")
            continue

        # Extract content and script from the specific template snippet
        content_match = re.search(r'<!-- Simulation Content -->(.*?)<!-- Simulation Script -->', specific_html, re.DOTALL)
        script_match = re.search(r'<!-- Simulation Script -->(.*)', specific_html, re.DOTALL)

        sim_content = content_match.group(1).strip() if content_match else '<p>Error: Simulation content not found in template.</p>'
        sim_script = script_match.group(1).strip() if script_match else '<script>console.error("Simulation script not found in template.");</script>'

        # Prepare context for rendering
        context = {
            'title': row['title'],
            'short_desc': row['short_desc'],
            'beginners_guide_html': get_beginners_guide(row['long_desc_md']),
            'sim_config_json': json.dumps(row),
            'simulation_content': sim_content,
            'simulation_script': sim_script,
        }

        # Render the final HTML
        final_html = render_template(base_html, context)

        # Write the output file
        output_filename = f"{row['id']}_{row['slug']}.html"
        output_path = os.path.join(args.out, output_filename)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(final_html)

        generated_files.append({
            'path': f"../{args.out}/{output_filename}", # Relative path from site/ to output/
            'title': row['title']
        })
        print(f"  -> Created {output_path}")

    # Generate the index.html file
    index_path = os.path.join(args.site_dir, 'index.html')
    index_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>Black Hole Simulation Samples</title>
        <style>
            body { font-family: sans-serif; background-color: #f0f2f5; padding: 20px; }
            h1 { color: #0866ff; }
            ul { list-style: none; padding: 0; }
            li { background: #fff; margin: 5px 0; padding: 10px; border-radius: 5px; box-shadow: 0 1px 2px rgba(0,0,0,0.1); }
            a { text-decoration: none; color: #1c1e21; }
            a:hover { color: #0866ff; }
        </style>
    </head>
    <body>
        <h1>Simulation Samples</h1>
        <ul>
    """
    for file_info in generated_files:
        index_content += f'        <li><a href="{file_info["path"]}" target="_blank">{file_info["title"]}</a></li>\n'
    index_content += """
        </ul>
    </body>
    </html>
    """
    with open(index_path, 'w', encoding='utf-8') as f:
        f.write(index_content)
    print(f"  -> Created {index_path}")
    print("\nGeneration complete.")

if __name__ == "__main__":
    main()
