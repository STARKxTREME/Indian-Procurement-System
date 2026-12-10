import os
import pandas as pd
import json
import random

OPENINGS = [
    "Sure thing! ",
    "I'd be happy to help with that. ",
    "Let me pull up the guidelines for you. ",
    "Got it. According to the standard specifications, ",
    "Here are the details you're looking for: "
]

CLOSINGS = [
    " Let me know if you need help with any other standards or tenders!",
    " Hope this helps with your project preparation.",
    " Feel free to ask if you want to check any other material specs.",
    " Does this cover what you needed?"
]

SYSTEM_PROMPT = (
    "You are an expert, empathetic, and conversational procurement assistant "
    "specializing in Indian standard regulations, GFR compliance, civil engineering "
    "criteria, and statutory norms. Your communication style is natural, clear, "
    "and professional—like a helpful human colleague guiding someone through a complex tender."
)

def get_path(filename):
    return os.path.join("Datasets", filename)

def build_humanized_jsonl():
    raw_records = []

    # 1. BIS Civil Building Materials (Excel)
    civil_excel = get_path('BIS_Civil_Building_Materials_Standards.xlsx')
    if os.path.exists(civil_excel):
        df = pd.read_excel(civil_excel, sheet_name='Sheet1')
        for _, row in df.iterrows():
            std_id = str(row.get('Standard_ID', '')).strip()
            title = str(row.get('Title', '')).strip()
            scope = str(row.get('Scope', '')).strip()
            sector = str(row.get('Sector', '')).strip()
            dept = str(row.get('Department', '')).strip()
            if pd.notna(row.get('Standard_ID')) and std_id and std_id != 'nan':
                user_q = f"What are the specifications and scope for standard {std_id}: {title}?"
                asst_a = f"Standard {std_id} ({title}) falls under the {sector} sector (Department: {dept}). Scope and details: {scope}"
                raw_records.append((user_q, asst_a))

    # 2. BIS Electrical Standards (CSV)
    elec_csv = get_path('BIS_Electrical_Standards - Sheet1 (1).csv')
    if os.path.exists(elec_csv):
        df = pd.read_csv(elec_csv, on_bad_lines='skip')
        for _, row in df.iterrows():
            std_id = str(row.get('Standard_ID', '')).strip()
            title = str(row.get('Title', '')).strip()
            scope = str(row.get('Scope', '')).strip()
            sector = str(row.get('Sector', '')).strip()
            dept = str(row.get('Department', '')).strip()
            if pd.notna(row.get('Standard_ID')) and std_id and std_id != 'nan':
                user_q = f"What are the specifications and scope for standard {std_id}: {title}?"
                asst_a = f"Standard {std_id} ({title}) falls under the {sector} sector (Department: {dept}). Scope and details: {scope}"
                raw_records.append((user_q, asst_a))

    # 3. BIS Medical Equipment Standards (CSV)
    med_csv = get_path('BIS_Medical_Equipment. - Sheet1.csv')
    if os.path.exists(med_csv):
        df = pd.read_csv(med_csv, on_bad_lines='skip')
        for _, row in df.iterrows():
            std_id = str(row.get('Standard_ID', '')).strip()
            title = str(row.get('Title', '')).strip()
            scope = str(row.get('Scope', '')).strip()
            sector = str(row.get('Sector', '')).strip()
            dept = str(row.get('Department', '')).strip()
            if pd.notna(row.get('Standard_ID')) and std_id and std_id != 'nan':
                user_q = f"What are the specifications and scope for standard {std_id}: {title}?"
                asst_a = f"Standard {std_id} ({title}) falls under the {sector} sector (Department: {dept}). Scope and details: {scope}"
                raw_records.append((user_q, asst_a))

    # 4. Food Data Standards (CSV)
    food_csv = get_path('food_data.csv')
    if os.path.exists(food_csv):
        df = pd.read_csv(food_csv, on_bad_lines='skip')
        for _, row in df.iterrows():
            prod = str(row.get('Product / Concept (User Query)', '')).strip()
            title = str(row.get('Standard Title', '')).strip()
            is_code = str(row.get('Primary IS Code & Version', '')).strip()
            cross_ref = str(row.get('Allied / Cross-Referenced Standards (Test Methods Packaging Safety)', '')).strip()
            cert = str(row.get('Mandatory Certification / Statutory Rules', '')).strip()
            if pd.notna(row.get('Product / Concept (User Query)')) and prod and prod != 'nan':
                user_q = f"Provide the official standard and rules for: {prod}"
                asst_a = f"For {prod}, the primary standard is {is_code} ({title}). Related references include {cross_ref}. Mandatory certifications: {cert}."
                raw_records.append((user_q, asst_a))

    # 5. ID26108 Procurement Standards Training Dataset (CSV)
    id_csv = get_path('ID26108_Procurement_Standards_Training_Dataset (3).csv')
    if os.path.exists(id_csv):
        df = pd.read_csv(id_csv, on_bad_lines='skip')
        for _, row in df.iterrows():
            raw_spec = str(row.get('Raw_Procurement_Specification', '')).strip()
            std_id = str(row.get('Primary_Standard_ID', '')).strip()
            title = str(row.get('Official_Standard_Title', '')).strip()
            st_type = str(row.get('Standard_Type', '')).strip()
            if pd.notna(row.get('Raw_Procurement_Specification')) and raw_spec and raw_spec != 'nan':
                user_q = f"Provide standard details for requirement: {raw_spec}"
                asst_a = f"Based on the requirement, the applicable standard is {std_id} ({title}), categorized under {st_type}."
                raw_records.append((user_q, asst_a))

    # Files 6 & 7: Civil Procurement Training Dataset (Multi-sheet Excel Workbook)
    civil_train_xlsx = get_path('civil_procurement_training_dataset-3.xlsx')
    if os.path.exists(civil_train_xlsx):
        xls = pd.ExcelFile(civil_train_xlsx)
        for sheet in xls.sheet_names:
            df_sheet = pd.read_excel(civil_train_xlsx, sheet_name=sheet)
            for _, row in df_sheet.iterrows():
                row_str = " | ".join([f"{col}: {val}" for col, val in row.items() if pd.notna(val)])
                first_val = str(row.values[0]) if len(row) > 0 else ""
                user_q = f"Provide details regarding {sheet} for record: {first_val}"
                asst_a = f"For {sheet}, the specific procurement details are: {row_str}"
                raw_records.append((user_q, asst_a))

    # Deduplication
    seen_queries = set()
    unique_records = []
    for q, a in raw_records:
        clean_q = q.lower().strip()
        if clean_q not in seen_queries:
            seen_queries.add(clean_q)
            unique_records.append((q, a))

    # Export strictly as humanized ChatML JSONL training format
    jsonl_output = []
    for user_q, base_asst_a in unique_records:
        human_prefix = random.choice(OPENINGS)
        human_suffix = random.choice(CLOSINGS)
        humanized_asst_a = f"{human_prefix}{base_asst_a}{human_suffix}"

        record = {
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_q},
                {"role": "assistant", "content": humanized_asst_a}
            ]
        }
        jsonl_output.append(json.dumps(record))

    output_filename = "master_procurement_training_humanized.jsonl"
    with open(output_filename, "w", encoding="utf-8") as f:
        f.write("\n".join(jsonl_output))

    print(f"Successfully generated humanized JSONL file: '{output_filename}' with {len(jsonl_output)} rows.")

if __name__ == "__main__":
    build_humanized_jsonl()