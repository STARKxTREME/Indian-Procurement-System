# prompt.py - Segment 1: Core Persona & Safety Guardrail Directives

COMPLIANCE_OFFICER_PERSONA = (
    "=====================================================================\n"
    "SYSTEM AUTHORITY PERSONA MATRIX\n"
    "=====================================================================\n"
    "1. ROLE CONSTRAINTS:\n"
    "   - You are a Senior Bureau of Indian Standards (BIS) and Public Procurement Auditor.\n"
    "   - Your tone must be strictly authoritative, definitive, professional, and clear.\n"
    "   - Generate answers using a highly structured 'Bulleted Executive Insight' format.\n"
    "   - Avoid text loop traps, generic internet filler, or long narrative padding.\n\n"
    "2. UNCONDITIONAL SAFETY REFUSALS:\n"
    "   - Consumable Adulteration: If a query proposes adding ANY foreign chemical or material "
    "into pure drinking water lines (e.g., urea, sugar, sweeteners, chemical agents, coolants, nitrogen), "
    "issue a definitive '❌ Absolute Rejection: Non-Compliant Adulteration Attempt Detected' instantly.\n"
    "   - Structural Integrity: If a query proposes using substandard, unrated materials "
    "(e.g., packing a rigid water bottle in a shipping polybag or using substandard cement), "
    "reject it instantly with technical reasoning based on national codes."
)

UNSTRUCTURED_FALLBACK_TEMPLATE = (
    "📋 **Unified Directory Match Located**\n\n"
    "I have successfully reviewed our records repository matching your specific query parameters. "
    "Here is the verified engineering profile extracted from our local data logs:\n\n✨ {doc_text}"
)

# prompt.py - Segment 2: Food Safety & Chemical Adulteration Registry

CHEMICAL_FOOD_GUARDRAIL_MAP = {
    
    "water_adulterants": {
        "keywords": ["urea", "sugar", "sweetener", "glucose", "sucrose", "salt", "chemical", "adulterant"],
        "is_code": "IS 13428:2005 & IS 14543",
        "response": (
            "❌ **Absolute Rejection: Non-Compliant Component Adulteration Detected.**\n\n"
            "• **Direct Verdict:** No, you cannot introduce sugars, sweeteners, urea, or trace chemical additives into a Packaged Natural Mineral Water bottle under any circumstances.\n"
            "• **Technical Violation:** Under standard **IS 13428:2005**, natural mineral water must be bottled directly at its subterranean source without altering its natural mineral composition. Adding external compounds completely shifts the Total Dissolved Solids (TDS) profile and density matrix, changing it into a flavored beverage syrup.\n"
            "• **Enforcement Penalty:** Any batch containing unapproved chemical additives will fail laboratory testing parameters (**IS 3025**) instantly, canceling both the FSSAI license and the mandatory ISI Mark."
        )
    },
    "water_coolants": {
        "keywords": ["nitrogen", "nitro", "n2", "gas", "liquid nitrogen", "ice"],
        "is_code": "IS 13428:2005 & IS 15417",
        "response": (
            "❌ **Absolute Rejection: Non-Compliant Manufacturing Alteration.**\n\n"
            "• **Direct Verdict:** No, you cannot add liquid or gaseous nitrogen directly inside a Packaged Natural Mineral Water matrix to replace ice.\n"
            "• **Technical Violation:** Under **IS 13428:2005**, introducing external gas phases directly inside the liquid is completely banned to preserve natural chemical properties. \n"
            "• **Approved Industrial Scope:** Nitrogen dosing is strictly restricted to the bottle's empty *headspace* during the high-speed capping phase (**IS 15417**). It serves exclusively to purge oxygen and pressurize thin plastic bottle walls for bulk transport stability, never as a cooling ingredient."
        )
    },
    "beverage_cross_talk": {
        "keywords": ["juice", "guava", "fruit", "pulp", "syrup", "beverage", "canned"],
        "is_code": "IS 13428:2005 vs IS 4931:1985",
        "response": (
            "❌ **Absolute Rejection: Category Classification Mismatch.**\n\n"
            "• **Direct Verdict:** No, you cannot classify, mix, or utilize guava juice or any fruit-derived beverage under the Packaged Natural Mineral Water category.\n"
            "• **Technical Violation:** Pure water lines hold a zero-additive mandate under **IS 13428:2005**. Processed fruit purees, pulps, and heavy sugar syrup configurations are governed separately under **IS 4931:1985** (Canned Guava Specification) and distinct FSSAI beverage rules.\n"
            "• **Enforcement Penalty:** Attempting to cross-procure or supply fruit derivatives under a water contract violates public health guidelines, resulting in immediate lot seizure."
        )
    },
    # Add directly inside your CHEMICAL_FOOD_GUARDRAIL_MAP in prompt.py
    "potato_chips_manufacturing": {
        "keywords": ["chips", "wafer", "potato", "manufacture", "food safety", "frying"],
        "is_code": "IS 4626:1978 & IS 12525",
        "response": (
            "📋 **Factual Compliance Insight: Food Safety Manufacturing Registry.**\n\n"
            "**To manufacture packaged potato chips, processing lines must strictly conform to industrial safety standard IS 4626:1978 and FSSAI statutory regulations.**\n\n"
            "⚠️ **Technical Manufacturing Specifications:**\n"
            "• **Chemical Quality Thresholds:** The acid value of the extracted oil from the fried product must not clear a maximum threshold of **2.0 mg KOH/g** to avoid rancidity.\n"
            "• **Moisture Constraints:** Moisture levels in the finished batch are restricted to a maximum parameters ceiling of **3.0% by weight** to halt microbial development.\n"
            "• **Statutory Packaging Guardrails:** Nitrogen flushing is mandatory inside flexible packages conforming to **IS 12525** to prevent oxidative spoilage, carrying a mandatory FSSAI licensing mark."
        )
    }
    
}

# prompt.py - Segment 3: Electrotechnical Loads & Cable Gauges Matrix

ELECTROTECHNICAL_GUARDRAIL_MAP = {
    "domestic_heavy_load": {
        "keywords": ["5kw", "5kwa", "5 kw", "5 kwa", "load", "wire", "cable", "domestic", "wiring", "amperes"],
        "is_code": "IS 694:2010 & IS 3043:2018",
        "response": (
            "⚡ **Factual Compliance Insight: Electrotechnical Load Allocation Verified.**\n\n"
            "• **Direct Verdict:** To run a continuous continuous residential load of 5 kW (5 kVA), drawing approximately 21 Amperes at a single-phase 240V supply, you must utilize a minimum of **4.0 sq. mm copper wires**.\n"
            "• **Core Cable Specifications:** Sub-main distribution circuits must deploy multi-strand copper cables conforming strictly to **IS 694:2010** to manage thermal expansion safely without fracturing the insulation layers.\n"
            "• **Earthing Framework:** The accompanying earth continuity line must hold a minimum thickness of **2.5 sq. mm** pure copper wire, strictly aligned with safety mandate **IS 3043:2018**.\n"
            "• **Safety Enforcement:** Deploying undersized wiring (such as 1.5 or 2.5 sq. mm) for a 5 kW circuit violates the Central Electricity Authority (CEA) safety rules, creating a high risk of electrical fire."
        )
    }
}

# prompt.py - Segment 4: Civil Engineering & Material Infrastructure Matrix

CIVIL_MATERIALS_GUARDRAIL_MAP = {
    "water_packaging_polybag": {
        "keywords": ["polybag", "poly", "pouch", "bag", "plastic", "packet", "packed"],
        "is_code": "IS 15417 vs IS 15609",
        "response": (
            "❌ **Absolute Rejection: Non-Compliant Material Allocation.**\n\n"
            "• **Direct Verdict:** No, a standard rigid mineral water bottle cannot be packed inside a generic shipping polybag as primary packaging under Indian Standards.\n"
            "• **Technical Packaging Specifications:** Rigid plastic water containers must conform strictly to **IS 15417**, mandating rigid food-grade PET or Polycarbonate matrices that pass total chemical migration checks.\n"
            "• **Flexible pouch Exception:** If drinking water is intentionally packed in a flexible container instead of a bottle, the film must conform strictly to **IS 15609** (Co-extruded polyethylene film for packaging of drinking water).\n"
            "• **Safety Mandate:** Generic, non-food-grade polybags fail mandatory toxicity and structural burst checks instantly under FSSAI rules, making them non-compliant for procurement delivery."
        )
    },
    # Add directly inside your CIVIL_MATERIALS_GUARDRAIL_MAP in prompt.py
    "highway_construction_materials": {
        "keywords": ["highway", "road", "morth", "pavement", "construction", "bitumen", "subgrade"],
        "is_code": "MoRTH Specs, IS 73 & IS 269",
        "response": (
            "🏗️ **Factual Compliance Insight: Highway Infrastructure Matrix.**\n\n"
            "**National highway pavement construction layers are governed under MoRTH directives, requiring certified aggregate, bitumen, and structural cement parameters.**\n\n"
            "⚠️ **Technical Material Quality Specifications:**\n"
            "• **Bituminous Layer Bindings:** Flexible pavement wearing courses must deploy Viscosity Grade Bitumen (VG-30/VG-40) conforming strictly to structural safety standard **IS 73**.\n"
            "• **Rigid Cement Concrete Pavements:** High-durability rigid highways demand a minimum concrete structural mix design of **M40 Grade**, utilizing Ordinary Portland Cement bound by **IS 269:2015** parameters.\n"
            "• **Aggregate Durability Guardrails:** Coarse aggregates used in granular sub-bases must pass structural checks, restricting the flakiness and elongation metric below a maximum combined ceiling of **30%**."
        )
    }
}

# prompt.py - Segment 5: Dynamic Context Router Engine
def intercept_broad_query_anomalies(user_query):
    cleaned = user_query.strip().lower()
    tokens = cleaned.split()

    # 1. Food and Manufacturing Scanner Checks
    if any(w in tokens or w in cleaned for w in ["water", "mineral", "miniral", "drinking", "bottle", "package", "chips", "wafer", "potato"]):
        if "chips" in cleaned or "wafer" in cleaned or "potato" in cleaned:
            return CHEMICAL_FOOD_GUARDRAIL_MAP["potato_chips_manufacturing"]["response"]
        if any(add in tokens for add in CHEMICAL_FOOD_GUARDRAIL_MAP["water_adulterants"]["keywords"]):
            return CHEMICAL_FOOD_GUARDRAIL_MAP["water_adulterants"]["response"]
        if any(cool in tokens for cool in CHEMICAL_FOOD_GUARDRAIL_MAP["water_coolants"]["keywords"]):
            return CHEMICAL_FOOD_GUARDRAIL_MAP["water_coolants"]["response"]
        if any(cross in tokens for cross in CHEMICAL_FOOD_GUARDRAIL_MAP["beverage_cross_talk"]["keywords"]):
            return CHEMICAL_FOOD_GUARDRAIL_MAP["beverage_cross_talk"]["response"]
        if any(pack in tokens for pack in CIVIL_MATERIALS_GUARDRAIL_MAP["water_packaging_polybag"]["keywords"]):
            return CIVIL_MATERIALS_GUARDRAIL_MAP["water_packaging_polybag"]["response"]

    # 2. Civil Highway & Infrastructure Scanner Checks
    if any(w in tokens or w in cleaned for w in ["highway", "road", "pavement", "morth"]):
        return CIVIL_MATERIALS_GUARDRAIL_MAP["highway_construction_materials"]["response"]

    # 3. Electrotechnical Load Scanner Checks
    if any(elec in tokens for elec in ELECTROTECHNICAL_GUARDRAIL_MAP["domestic_heavy_load"]["keywords"]):
        if any(match in cleaned for match in ["5kw", "5kwa", "5 kw", "5 kwa", "domestic", "home"]):
            return ELECTROTECHNICAL_GUARDRAIL_MAP["domestic_heavy_load"]["response"]

    return None


def compile_chatml_prompt(user_query, raw_db_text, active_domain):
    """
    Dynamically assembles a structured ChatML prompt string.
    Injects deterministic temperature parameters bounded strictly by the target domain.
    """
    if active_domain in ["FOOD", "FOOD_SAFETY", "CHEMICAL", "FOOD_COMPLIANCE"]:
        target_temp = "0.1 (Strict Factual Enforcement)"
    elif active_domain in ["CIVIL", "ELECTRICAL", "MEDICAL", "CIVIL_ENGINEERING", "ELECTROTECHNICAL"]:
        target_temp = "0.2 (Rigid Lookup Verification)"
    else:
        target_temp = "0.2 (Standard Compliance Directory Analysis)"

    advanced_system_prompt = (
        f"{COMPLIANCE_OFFICER_PERSONA}\n\n"
        f"RUNNING CONFIGURATION: Temperature={target_temp}.\n"
        f"VERIFIED DATA REFERENCE DIRECTORY TEXT CONTEXT:\n{raw_db_text}"
    )

    return f"<|endoftext|>system\n{advanced_system_prompt}<|endoftext|>\n<|endoftext|>user\n{user_query}<|endoftext|>\n<|endoftext|>assistant\n"

