import json
import re

def parse_drills(raw_file, output_file):
    drills = []
    current_category = ""
    current_subcategory = ""
    drill_id_counter = 1

    # Mapping keywords to intensity
    # Low (1): tactial talk, walking, standing still
    # Medium (2): jogging, passing patterns, rondos
    # High (3): sprinting, 1v1 battles, transition games
    
    # We will set defaults based on category, then refine.
    category_intensity_map = {
        "Passing & Possession": "Medium",
        "Finishing & Shooting": "Medium", # Often explosive but lots of standing? Let's say Medium-High, but default Medium.
        "Defense": "Medium",
        "Dribbling & Ball Mastery": "Medium",
        "Tactical & Game Situations": "Medium",
        "Physical & Conditioning": "High",
        "Goalkeeping": "Medium" # GK specific
    }

    # Keyword overrides
    high_keywords = ["sprint", "transition", "chaos", "blitz", "explosive", "shuttle", "box-to-box", "1v1", "hunting", "press"]
    low_keywords = ["walk", "talk", "shadow", "shape", "tactics", "reaction save", "distribution"] # GK reaction is high burst but low overall load? actually reaction saves are high intensity. 
    # Let's keep it simple.

    with open(raw_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    for line in lines:
        line = line.strip()
        if not line:
            continue

        # Category detection (1. Passing ...)
        cat_match = re.match(r'^\d+\.\s+(.+)', line)
        if cat_match:
            current_category = cat_match.group(1).split('(')[0].strip()
            continue

        # Subcategory detection (* Rondo Variations:)
        if line.startswith('*') and line.endswith(':'):
            current_subcategory = line[1:-1].strip()
            continue

        # Drill detection (* Drill Name)
        if line.startswith('*'):
            drill_name = line[1:].strip()
            
            # Estimate Intensity
            intensity = category_intensity_map.get(current_category, "Medium")
            
            name_lower = drill_name.lower()
            if any(k in name_lower for k in high_keywords):
                intensity = "High"
            elif any(k in name_lower for k in low_keywords):
                intensity = "Low"
            
            # Specific overrides based on user's examples
            if "rondo" in name_lower:
                intensity = "Medium"
            if "shadow" in name_lower:
                intensity = "Low"
            
            drills.append({
                "id": str(drill_id_counter),
                "name": drill_name,
                "category": current_category,
                "subcategory": current_subcategory,
                "intensity": intensity
            })
            drill_id_counter += 1

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(drills, f, indent=4)
    
    print(f"Successfully processed {len(drills)} drills into {output_file}")

if __name__ == "__main__":
    parse_drills(
        'backend/data/raw_drills.txt',
        'backend/data/drills.json'
    )
