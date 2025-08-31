#!/usr/bin/env python3
"""
add_management_id.py

This script processes KiCad 6+ schematic symbol library files (.kicad_sym) and ensures that every symbol
has a unique Management_ID field assigned. If a symbol is missing a Management_ID, one will be generated.
If a duplicate is found, it will be replaced with a new unique one.

Additionally:
- The script creates a backup of the original folder before making any changes.
- A CSV file is generated with all symbols and their metadata fields, similar to a BOM export.
"""

import sys
import os
import uuid
import re
import shutil
import csv


# -------------------------------------------------------------------------------------
# UTILITY FUNCTIONS
# -------------------------------------------------------------------------------------

def generate_id(existing_ids):
    """
    Generate a new unique 32-character alphanumeric ID (UUID-like).
    - Uses Python's uuid.uuid4().hex to generate a 32-character hex string.
    - Ensures the ID has never been generated before in this run by checking against existing_ids.
    - Adds the new ID to existing_ids before returning it.
    """
    while True:
        new_id = uuid.uuid4().hex  # e.g., "9f8b0f36e2ab4c12adf91349f81fefb6"
        if new_id not in existing_ids:
            existing_ids.add(new_id)
            return new_id


def backup_folder(src_folder, backup_name="management_ID_Backup"):
    """
    Create a backup copy of the original symbol folder before making modifications.
    - The backup will be created in the directory where this script is executed.
    - The backup folder name defaults to "management_ID_Backup".
    - If the folder already exists, the script exits to prevent overwriting.
    """
    backup_path = os.path.join(os.getcwd(), backup_name)
    if os.path.exists(backup_path):
        print(f"Error: Backup folder '{backup_name}' already exists. Remove or rename it first.")
        sys.exit(1)
    shutil.copytree(src_folder, backup_path)
    print(f"Backup created at: {backup_path}")


# -------------------------------------------------------------------------------------
# SYMBOL PROCESSING
# -------------------------------------------------------------------------------------

def process_symbol_file(file_path, existing_ids, all_symbols, all_fields):
    """
    Process a single .kicad_sym file:
    - Reads the file contents.
    - Splits it into symbol definitions.
    - Ensures each symbol has a unique Management_ID.
    - Collects all symbol properties (metadata) for CSV output.
    - Rewrites the file only if changes were made.

    Parameters:
        file_path (str): Path to the .kicad_sym file.
        existing_ids (set): Set of all Management_IDs already seen to enforce uniqueness.
        all_symbols (list): List to collect symbol metadata dictionaries for CSV export.
        all_fields (set): Set of all property field names seen across all symbols.
    """
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    modified = False       # Tracks whether this file needs rewriting
    new_content = ""       # Will store the updated file contents

    # Split file into chunks: (symbol ...) blocks and other text
    symbol_blocks = re.split(r'(\(symbol\s+[^)]+)', content)

    for block in symbol_blocks:
        # Process only actual symbol definitions
        if block.strip().startswith("(symbol "):
            # -----------------------------------------------------------------
            # Extract the symbol name from the first line, e.g. (symbol Resistor ...)
            # -----------------------------------------------------------------
            match = re.match(r'\(symbol\s+([^\s)]+)', block.strip())
            symbol_name = match.group(1) if match else "UNKNOWN"

            # -----------------------------------------------------------------
            # Extract all properties (metadata fields) of this symbol
            # Each property line looks like:
            #   (property "FieldName" "FieldValue")
            # -----------------------------------------------------------------
            properties = dict()
            for m in re.finditer(r'\(property\s+"([^"]+)"\s+"([^"]*)"\)', block):
                key, value = m.group(1), m.group(2)
                properties[key] = value
                all_fields.add(key)

            # -----------------------------------------------------------------
            # Ensure Management_ID exists and is globally unique
            # -----------------------------------------------------------------
            if "Management_ID" in properties:
                current_id = properties["Management_ID"]
                if current_id in existing_ids:
                    # Duplicate detected → replace with new unique ID
                    new_id = generate_id(existing_ids)
                    block = re.sub(
                        r'\(property\s+"Management_ID"\s+"[0-9a-fA-F]+"\)',
                        f'(property "Management_ID" "{new_id}")',
                        block,
                        count=1
                    )
                    properties["Management_ID"] = new_id
                    modified = True
                else:
                    # ID is unique → keep it
                    existing_ids.add(current_id)
            else:
                # Missing Management_ID → insert new one
                new_id = generate_id(existing_ids)
                lines = block.splitlines()
                if len(lines) > 1:
                    indent = "  "  # KiCad property indentation convention
                    lines.insert(1, f'{indent}(property "Management_ID" "{new_id}")')
                    block = "\n".join(lines)
                    modified = True
                properties["Management_ID"] = new_id
                all_fields.add("Management_ID")

            # -----------------------------------------------------------------
            # Save this symbol's metadata (for CSV export later)
            # -----------------------------------------------------------------
            symbol_data = {"Symbol_Name": symbol_name}
            symbol_data.update(properties)
            all_symbols.append(symbol_data)

        # Append block (modified or not) to new_content
        new_content += block

    # If modifications were made → overwrite file
    if modified:
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(new_content)
        print(f"Updated: {file_path}")
    else:
        print(f"No changes needed: {file_path}")


# -------------------------------------------------------------------------------------
# CSV EXPORT
# -------------------------------------------------------------------------------------

def write_csv(all_symbols, all_fields, output_file="symbol_metadata.csv"):
    """
    Write all collected symbol metadata into a CSV file.
    - Columns include: Symbol_Name + all unique property field names.
    - Each row corresponds to a single symbol.
    - Missing property values are left blank.
    """
    fieldnames = ["Symbol_Name"] + sorted(all_fields)
    with open(output_file, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        for sym in all_symbols:
            writer.writerow(sym)
    print(f"Metadata CSV written to: {output_file}")


# -------------------------------------------------------------------------------------
# MAIN ENTRY POINT
# -------------------------------------------------------------------------------------

def main():
    """
    Main program flow:
    1. Parse command line argument for folder path.
    2. Backup the folder.
    3. Walk through all .kicad_sym files in the folder.
    4. Process each file to enforce Management_ID rules and collect metadata.
    5. Write out metadata CSV file.
    """
    if len(sys.argv) != 2:
        print("Usage: python add_management_id.py <folder_path>")
        sys.exit(1)

    folder_path = sys.argv[1]

    if not os.path.isdir(folder_path):
        print(f"Error: {folder_path} is not a directory.")
        sys.exit(1)

    # Step 1: Backup original folder
    backup_folder(folder_path)

    # Step 2: Initialize data structures
    existing_ids = set()     # Tracks all Management_IDs seen → ensures uniqueness
    all_symbols = []         # List of symbol metadata dictionaries for CSV
    all_fields = set()       # Set of all property names (used to build CSV header)

    # Step 3: Process all .kicad_sym files
    for root, _, files in os.walk(folder_path):
        for file in files:
            if file.endswith(".kicad_sym"):
                process_symbol_file(os.path.join(root, file), existing_ids, all_symbols, all_fields)

    # Step 4: Export all metadata to CSV
    write_csv(all_symbols, all_fields)


if __name__ == "__main__":
    main()
