# KiCad Symbol Management ID Tool

This tool is designed to augment schematic symbol libraries in **KiCad 6 and above** by ensuring that every symbol contains a globally unique `Management_ID` property. It was developed to align with the principles of the [AVR-Method](https://github.com/adamjvr/AVR-method), which emphasizes **Accountability, Versioning, and Repeatability** in hardware design workflows.

The script not only guarantees that each symbol is traceable with a unique identifier but also provides a **metadata export** (CSV) of all symbols and their properties, enabling BOM-like management of entire symbol libraries.

---

## 🔑 AVR-Method Context

The AVR-Method is a structured methodology for engineering projects that focuses on:

1. **Accountability** – Every asset in a design project should have a unique identifier to ensure it can be traced back and audited.
   - This script enforces accountability by ensuring every symbol in a library has a unique, non-recycled 32-character alphanumeric `Management_ID`.

2. **Versioning** – Design elements must be version-controlled to ensure reproducibility and historical tracking.
   - With this script, once a `Management_ID` is assigned, it is never duplicated. Even across multiple runs, uniqueness is preserved for the processed folder. This ensures proper symbol lifecycle management.

3. **Repeatability** – The process of building, modifying, and managing designs should be automated and deterministic.
   - This script achieves repeatability by automatically assigning missing IDs, replacing duplicates, and exporting metadata in a standardized CSV format that can be integrated into further workflows (e.g., BOM generation, library audits, or inventory systems).

By embedding `Management_ID`s into symbol libraries and exporting structured metadata, this tool directly supports the AVR-Method’s core goals.

---

## ⚙️ Features

- **Automatic Backup**
  Before any modification, the script creates a backup copy of the target library folder in the directory where the script is run.
  - Backup folder name: `management_ID_Backup`
  - If this folder already exists, the script will stop to prevent overwriting.

- **Globally Unique IDs**
  - Each symbol is guaranteed to have a unique `Management_ID`.
  - IDs are 32-character alphanumeric strings (UUIDv4 hex).
  - If a duplicate is found, it is replaced.
  - If missing, one is inserted.

- **Preserve and Extend Metadata**
  - Existing fields are preserved.
  - Only missing or duplicate `Management_ID`s are updated.

- **Comprehensive Metadata CSV Export**
  - After processing, the script generates a CSV file (`symbol_metadata.csv`) with all symbols and all property fields.
  - Columns:
    - `Symbol_Name` (from the `(symbol ...)` block)
    - `Management_ID`
    - Any additional custom or KiCad fields (e.g., `Reference`, `Value`, `Footprint`, etc.)

- **Cross-file Consistency**
  - The script works across all `.kicad_sym` files in the specified folder.
  - The uniqueness check applies globally, not just per file.

---

## 📂 Installation & Setup

### Requirements
- Python **3.7+** (recommended: Python 3.10 or newer)
- A KiCad symbol library folder (KiCad v6+ `.kicad_sym` format)

### Clone or Download
Save the script `add_management_id.py` to your local machine.

---

## ▶️ Usage

### Command
```bash
python add_management_id.py <folder_path>
<folder_path>: Path to the folder containing your KiCad 6+ symbol library files.
```
### The script will:

Create a backup of the entire folder.

Process all .kicad_sym files inside it.

Add/ensure unique Management_IDs.

Write symbol_metadata.csv in the working directory.

```bash
python add_management_id.py ./My_KiCad_Library
```
### Example 1 – Process a single library folder

```bash
python add_management_id.py ./My_KiCad_Library
```
