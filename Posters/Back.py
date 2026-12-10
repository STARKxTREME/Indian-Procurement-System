# build_booth_posters.py
"""
IPS (Indian Procurement System) by BLUECODEx
Modern, Flat 2D High-Contrast Exhibition Stall Branding Suite
Generates high-resolution layout assets for Purvanchal Innovation Samvaad 2026.
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches

# Global Modern Brand Color Palette (Solid Flat Colors, Zero Gradients, Zero Shadows)
C_CANVAS   = "#FFFFFF"  # Pure Pristine White Background
C_INK      = "#0F172A"  # Deep Obsidian Slate for maximum readability
C_SOFT     = "#475569"  # Cool Muted Gray for supporting subtitles
C_ACCENT   = "#2563EB"  # Tech Blue Brand Identifier Core
C_GUARD    = "#DC2626"  # Strict Rejection Red Signal Core

def draw_back_wall():
    """Generates the Main Hero Panel (8 ft Height x 6.6 ft Width)"""
    fig, ax = plt.subplots(figsize=(6.6, 8.0), dpi=300)
    ax.set_xlim(0, 6.6)
    ax.set_ylim(0, 8.0)
    ax.axis('off')
    
    # Base Solid White Canvas Background
    ax.add_patch(patches.Rectangle((0, 0), 6.6, 8.0, color=C_CANVAS))
    
    # 1. 1.2 FT TOP LOGO SPACE (Left completely empty for official summit markings)
    ax.text(3.3, 7.4, "[ SUMMIT OFFICIAL LOGO BAND AREA ]\n(Leaves 1.2 Feet Blank Margin for Host Event Branding)", 
            color="#94A3B8", fontsize=7.5, ha='center', va='center', weight='medium', style='italic')

    # 2. BRAND TITLE LAYOUT (Asymmetrical Modern Alignment)
    ax.text(0.5, 6.2, "IPS", color=C_ACCENT, fontsize=32, ha='left', va='center', weight='black')
    ax.text(0.5, 5.7, "INDIAN PROCUREMENT SYSTEM", color=C_INK, fontsize=16, ha='left', va='center', weight='bold')
    
    # Minimalist structural accent line below title
    ax.add_patch(patches.Rectangle((0.5, 5.4), 1.5, 0.04, color=C_ACCENT))
    
    ax.text(0.5, 5.1, "AI-Powered National Compliance & Indian Standards (BIS) Verification Engine", 
            color=C_SOFT, fontsize=9, ha='left', va='center', weight='medium')
    ax.text(0.5, 4.8, "Developed by BLUECODEx", color=C_ACCENT, fontsize=8, ha='left', va='center', weight='bold', style='italic')

    # 3. CONTENT PILLARS (Clean Vertical Columns with Solid Accents)
    pillars = [
        {"x": 0.5, "title": "01 // SOVEREIGN DATA PRIVACY", "text": "• 100% Local hardware cluster execution.\n• Operates entirely without external cloud keys.\n• Guarantees data isolation for public works files.\n• Natively accelerated via local Mac hardware."},
        {"x": 2.5, "title": "02 // SCHEMA NORMALIZATION", "text": "• Custom Multi-Key Normalizer layout maps.\n• Seamlessly links shifting departmental headers.\n• Unifies data from BIS, GeM, CPWD, & FSSAI.\n• Completely eliminates layout 'None' text loops."},
        {"x": 4.5, "title": "03 // ALIGNED INTEGRITY GATES", "text": "• Trained on multi-turn ChatML syntax lines.\n• Fine-tuned with Target Loss Masking constraints.\n• Optimized via Direct Preference Optimization (DPO).\n• Zero-hallucination factual token enforcement."}
    ]
    
    for p in pillars:
        # Minimal border box anchor card
        ax.add_patch(patches.Rectangle((p["x"], 1.5), 1.6, 2.8, fill=False, edgecolor="#E2E8F0", linewidth=1.5))
        # Top color flag tag indicator
        ax.add_patch(patches.Rectangle((p["x"], 4.25), 1.6, 0.05, color=C_ACCENT))
        
        ax.text(p["x"] + 0.1, 4.0, p["title"], color=C_INK, fontsize=7.5, ha='left', va='center', weight='bold')
        ax.text(p["x"] + 0.1, 2.8, p["text"], color=C_SOFT, fontsize=6.5, ha='left', va='center', linespacing=1.6, weight='medium')

    # 4. BASE ECOSYSTEM FOOTNOTE
    ax.add_patch(patches.Rectangle((0.5, 0.6), 5.6, 0.4, color="#F8FAFC", zorder=1))
    ax.text(3.3, 0.8, "🚀 Distributed LAN Cluster Live Edge Deployment Target Node: http://192.168.31.230:5000", 
            color=C_ACCENT, fontsize=8, ha='center', va='center', weight='bold')

    plt.tight_layout()
    plt.savefig("stall_1_back_wall_8x6.6.png", bbox_inches='tight', pad_inches=0)
    plt.close()
    print("✨ Exported Modern Back Wall Banner Canvas [8ft x 6.6ft] -> 'stall_1_back_wall_8x6.6.png'")

def draw_left_wall():
    """Generates the Left Side Wall (6 ft Height x 3 ft Width)"""
    fig, ax = plt.subplots(figsize=(3.0, 6.0), dpi=300)
    ax.set_xlim(0, 3.0)
    ax.set_ylim(0, 6.0)
    ax.axis('off')
    ax.add_patch(patches.Rectangle((0, 0), 3.0, 6.0, color=C_CANVAS))
    
    # Modern clean heading block
    ax.text(0.3, 5.5, "IPS // THE SYSTEM AUDIT CHALLENGE", color=C_INK, fontsize=10, ha='left', va='center', weight='bold')
    ax.add_patch(patches.Rectangle((0.3, 5.3), 0.8, 0.03, color=C_GUARD))
    
    challenges = (
        "❌ TERMINOLOGY DISCONNECTEDNESS\n"
        "Shifting department spreadsheet labels cause traditional database lookups\n"
        "to fail or drop critical variables.\n\n"
        "❌ TERM MIX-UPS & TYPOS\n"
        "Engineers type loose descriptions with spelling mistakes, breaking exact\n"
        "keyword relational search matrices.\n\n"
        "❌ THE HALLUCINATION VECTOR\n"
        "Generic AI engines invent ungrounded IS codes, creating physical safety\n"
        "vulnerabilities in infrastructure and food supplies."
    )
    ax.text(0.3, 4.0, challenges, color=C_SOFT, fontsize=6.5, ha='left', va='center', linespacing=1.5, weight='medium')
    
    ax.text(0.3, 2.5, "IPS // NEURAL ALIGNMENT PIPELINE", color=C_INK, fontsize=10, ha='left', va='center', weight='bold')
    ax.add_patch(patches.Rectangle((0.3, 2.3), 0.8, 0.03, color=C_ACCENT))
    
    methodology = (
        "⚙️ SUPERVISED FINE-TUNING (SFT):\n"
        "Multi-turn ChatML prompt packaging forces attention mechanisms to obey\n"
        "national regulatory parameters. Target Loss Masking skips prompt noise\n"
        "entirely to optimize weight shifts only for factual compliance.\n\n"
        "⚙️ DIRECT PREFERENCE OPTIMIZATION (DPO):\n"
        "Locks alignment directly into the active policy model probabilities relative\n"
        "to a frozen reference snapshot. Rewards clean bulleted insights while\n"
        "reducing repetition loops to zero."
    )
    ax.text(0.3, 1.2, methodology, color=C_SOFT, fontsize=6.5, ha='left', va='center', linespacing=1.5, weight='medium')

    plt.tight_layout()
    plt.savefig("stall_2_left_wall_6x3.png", bbox_inches='tight', pad_inches=0)
    plt.close()
    print("✨ Exported Modern Left Side Wall Poster [6ft x 3ft] -> 'stall_2_left_wall_6x3.png'")

def draw_right_wall():
    """Generates the Right Side Wall (6 ft Height x 3 ft Width)"""
    fig, ax = plt.subplots(figsize=(3.0, 6.0), dpi=300)
    ax.set_xlim(0, 3.0)
    ax.set_ylim(0, 6.0)
    ax.axis('off')
    ax.add_patch(patches.Rectangle((0, 0), 3.0, 6.0, color=C_CANVAS))
    
    ax.text(0.3, 5.5, "IPS // END-TO-END PROCESSING PIPELINE", color=C_INK, fontsize=10, ha='left', va='center', weight='bold')
    ax.add_patch(patches.Rectangle((0.3, 5.3), 1.2, 0.03, color=C_ACCENT))
    
    stages = [
        {"num": "STAGE 01", "title": "FUZZY REACTION INTAKE GATING", "body": "Distributed React interface captures raw entries. Local token word-splitting arrays cleanly catch spelling variances natively."},
        {"num": "STAGE 02", "title": "DETERMINISTIC INTENT GUARDRAILS", "body": "Fuzzy scanners check incoming strings across prompt.py. Unauthorized component adulteration attempts trigger immediate absolute rejections."},
        {"num": "STAGE 03", "title": "DENSE SCHEMA NORMALIZATION", "body": "Requests are query-routed to local ChromaDB via Mac GPU (mps). Custom parsing blocks unify mismatching spreadsheet layouts into a single schema."},
        {"num": "STAGE 04", "title": "BULLETED INSIGHT DELIVERY", "body": "DPO weights completely suppress structural filler text, outputting clean, scannable nodes detailing Scope, Technical Limits, and Certifications."}
    ]
    
    y_pos = 4.6
    for s in stages:
        ax.text(0.3, y_pos, f"▪ {s['num']} // {s['title']}", color=C_INK, fontsize=7, ha='left', va='center', weight='bold')
        ax.text(0.3, y_pos - 0.25, s['body'], color=C_SOFT, fontsize=6, ha='left', va='center', linespacing=1.4, weight='medium')
        y_pos -= 1.1

    plt.tight_layout()
    plt.savefig("stall_3_right_wall_6x3.png", bbox_inches='tight', pad_inches=0)
    plt.close()
    print("✨ Exported Modern Right Side Wall Poster [6ft x 3ft] -> 'stall_3_right_wall_6x3.png'")

def draw_table_card():
    """Generates the Desk Interaction Card (A4 Dimension Aspect Ratio)"""
    fig, ax = plt.subplots(figsize=(2.1, 2.97), dpi=300)
    ax.set_xlim(0, 2.1)
    ax.set_ylim(0, 2.97)
    ax.axis('off')
    ax.add_patch(patches.Rectangle((0, 0), 2.1, 2.97, color=C_CANVAS))
    
    ax.text(0.15, 2.7, "IPS // INTERACTIVE DEMO", color=C_ACCENT, fontsize=10, ha='left', va='center', weight='black')
    ax.text(0.15, 2.55, "Test the system with these complex queries live:", color=C_INK, fontsize=6, ha='left', va='center', weight='bold')
    
    queries = [
        "💡 CATEGORY CLASSIFICATION CROSS-TALK\n'Can I use guava juice under mineral water category?'",
        "💡 ADULTERATION COMPLIANCE REFUSALS\n'Can I add sugar and urea inside packaged water?'",
        "💡 ELECTROTECHNICAL CIRCUIT CALCULATIONS\n'I want to run 5kW of load, what specific wire for domestic?'",
        "💡 COMPLEX HEAVY INFRASTRUCTURE RUNS\n'What is the requirement for building a 4 lane highway?'"
    ]
    
    y_pos = 2.1
    for q in queries:
        ax.text(0.15, y_pos, q, color=C_SOFT, fontsize=4.5, ha='left', va='center', linespacing=1.4, weight='medium')
        y_pos -= 0.45
        
    ax.add_patch(patches.Rectangle((0.15, 0.22), 1.8, 0.2, color="#F8FAFC"))
    ax.text(1.05, 0.32, "🔒 Sovereign Edge Cluster Core Active Node: 192.168.31.230:5000", color=C_ACCENT, fontsize=4.5, ha='center', va='center', weight='bold')

    plt.tight_layout()
    plt.savefig("stall_4_table_card_A4.png", bbox_inches='tight', pad_inches=0)
    plt.close()
    print("✨ Exported Modern Front Table Presentation Card [A4] -> 'stall_4_table_card_A4.png'")

if __name__ == "__main__":
    print("=" * 60)
    print("🎨 RUNNING STUDIO-GRADE GRAPHICS GENERATOR FOR BLUECODEx // IPS")
    print("=" * 60)
    draw_back_wall()
    draw_left_wall()
    draw_right_wall()
    draw_table_card()
    print("\n🎉 SUCCESS! All 4 contemporary flat vector posters generated flawlessly!")