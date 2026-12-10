import pandas as pd
import json

# 1. Load the Datasets
# ---------------------------------------------------------
df_medical = pd.read_csv("ID26108_Procurement_Standards_Training_Dataset (3).csv")
df_food = pd.read_csv("food_data.csv", on_bad_lines='skip')

# Read the three sheets from the civil Excel file, skipping the first row which is a title header
xls_civil = pd.ExcelFile("civil_procurement_training_dataset-3.xlsx")
df_civil_materials = pd.read_excel(xls_civil, sheet_name='Material_Quality_Specs', skiprows=1)
df_civil_risks = pd.read_excel(xls_civil, sheet_name='Contract_Risk_Rules', skiprows=1)
df_civil_vendors = pd.read_excel(xls_civil, sheet_name='Vendor_Eligibility', skiprows=1)

jsonl_data = []

# 2. Process Medical Procurement Data
# ---------------------------------------------------------
for _, row in df_medical.iterrows():
    system_msg = "You are an expert on the Indian standard procurement system. Provide standard details for given procurement items."
    user_msg = f"Provide the official standard and references for the following procurement requirement: {row['Raw_Procurement_Specification']}"
    assistant_msg = (
        f"Based on your requirement, the primary standard is {row['Primary_Standard_ID']} ({row['Official_Standard_Title']}). "
        f"It falls under the '{row['Standard_Type']}' category. The latest version is {row['Latest_Version_With_Amendments']}. "
        f"Relevant normative references include {row['Allied_And_Normative_References']}. "
        f"Mandatory certification: {row['Mandatory_Certification_Scheme']}."
    )
    
    jsonl_data.append(json.dumps({"messages": [{"role": "system", "content": system_msg}, {"role": "user", "content": user_msg}, {"role": "assistant", "content": assistant_msg}]}))

# 3. Process Food Procurement Data
# ---------------------------------------------------------
for _, row in df_food.iterrows():
    system_msg = "You are an expert on the Indian standard procurement system. Provide standard details for given procurement items."
    user_msg = f"Provide the official standard and rules for: {row['Product / Concept (User Query)']}"
    assistant_msg = (
        f"For this product, the primary standard is {row['Primary IS Code & Version']} ({row['Standard Title']}). "
        f"Related test and packaging standards include {row['Allied / Cross-Referenced Standards (Test Methods Packaging Safety)']}. "
        f"Mandatory certifications: {row['Mandatory Certification / Statutory Rules']}. "
        f"Food safety limits: {row['Allowed FSSAI Limit (Preservatives Food Color & Chemicals)']}."
    )
    
    jsonl_data.append(json.dumps({"messages": [{"role": "system", "content": system_msg}, {"role": "user", "content": user_msg}, {"role": "assistant", "content": assistant_msg}]}))

# 4. Process Civil Procurement Data (3 Sheets)
# ---------------------------------------------------------
# A. Material Quality Specifications
for _, row in df_civil_materials.iterrows():
    system_msg = "You are a civil engineering procurement expert specializing in Indian standards."
    user_msg = f"What are the material quality specifications and IS codes for {row['Material Category']}, specifically {row['Sub-Type / Grade']}?"
    assistant_msg = (
        f"The mandatory standard for {row['Sub-Type / Grade']} is {row['Mandatory BIS/IS Code']}. "
        f"Certification requirement: {row['Certification Requirement']}. "
        f"Critical chemical bounds: {row['Critical Chemical Bounds (Max %)']}. "
        f"Mechanical/Physical criteria: {row['Mechanical / Physical Criteria']}. "
        f"Standard sampling frequency is {row['Standard Sampling Frequency']} using test method {row['Field/Lab Test Method Reference']}."
    )
    
    jsonl_data.append(json.dumps({"messages": [{"role": "system", "content": system_msg}, {"role": "user", "content": user_msg}, {"role": "assistant", "content": assistant_msg}]}))

# B. Contract Risk Rules
for _, row in df_civil_risks.iterrows():
    system_msg = "You are an expert in General Financial Rules (GFR) and civil contract compliance in India."
    user_msg = f"Explain the rule for {row['Parameter Name']} during the {row['Procurement Phase / Context']} phase."
    assistant_msg = (
        f"According to {row['GFR / CPWD Reference Rule']}, the threshold for '{row['Parameter Name']}' is {row['Value Standard / Formula']}. "
        f"This applies {row['Applicable Threshold Boundary']}. "
        f"Regulatory enforcement action: {row['Regulatory Compliance Enforcement Action']}."
    )
    
    jsonl_data.append(json.dumps({"messages": [{"role": "system", "content": system_msg}, {"role": "user", "content": user_msg}, {"role": "assistant", "content": assistant_msg}]}))

# C. Vendor Eligibility
for _, row in df_civil_vendors.iterrows():
    system_msg = "You are an expert on vendor eligibility and evaluation in Indian civil procurement."
    user_msg = f"What is the eligibility requirement for {row['Parameter Name / Metric']} in the {row['Evaluation Domain']} domain?"
    assistant_msg = (
        f"For {row['Parameter Name / Metric']}, the standard requirement is {row['Standard Rule / Threshold Requirement']}. "
        f"This is evaluated as a {row['Evaluation Type']}. "
        f"Required verification evidence includes: {row['Verification Document Evidence Required']}. "
        f"Interpretation Logic: {row['Model Classification Interpretation Logic']}."
    )
    
    jsonl_data.append(json.dumps({"messages": [{"role": "system", "content": system_msg}, {"role": "user", "content": user_msg}, {"role": "assistant", "content": assistant_msg}]}))

# 5. Export Master Dataset
# ---------------------------------------------------------
output_file = "master_procurement_training.jsonl"
with open(output_file, "w") as f:
    f.write("\n".join(jsonl_data))

print(f"Dataset successfully unified and exported to {output_file}!")