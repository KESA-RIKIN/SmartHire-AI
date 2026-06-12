import re
from typing import Dict, List, Set, Tuple

# Predefined skills taxonomy mapped to common synonyms and regex patterns for accurate matching
SKILLS_TAXONOMY = {
    "Programming": {
        "Python": [r"\bpython\b"],
        "Java": [r"\bjava\b(?!\s*script)"],  # Lookahead to avoid matching JavaScript
        "C++": [r"\bc\+\+\b", r"\bcpp\b"],
        "JavaScript": [r"\bjavascript\b", r"\bjs\b"],
        "TypeScript": [r"\btypescript\b", r"\bts\b"]
    },
    "Cloud": {
        "AWS": [r"\baws\b", r"\bamazon web services\b"],
        "Azure": [r"\bazure\b", r"\bmicrosoft azure\b"],
        "GCP": [r"\bgcp\b", r"\bgoogle cloud\b", r"\bgoogle cloud platform\b"]
    },
    "ML": {
        "TensorFlow": [r"\btensorflow\b", r"\btf\b"],
        "PyTorch": [r"\bpytorch\b"],
        "Scikit-learn": [r"\bscikit-learn\b", r"\bsklearn\b"],
        "NLP": [r"\bnlp\b", r"\bnatural language processing\b"],
        "Computer Vision": [r"\bcomputer vision\b", r"\bopencv\b"]
    },
    "Databases": {
        "MySQL": [r"\bmysql\b"],
        "PostgreSQL": [r"\bpostgresql\b", r"\bpostgres\b"],
        "MongoDB": [r"\bmongodb\b", r"\bmongo\b"]
    },
    "DevOps": {
        "Docker": [r"\bdocker\b"],
        "Kubernetes": [r"\bkubernetes\b", r"\bk8s\b"],
        "Git": [r"\bgit\b", r"\bgithub\b", r"\bgitlab\b"]
    }
}

def extract_skills_from_text(text: str) -> Dict[str, List[str]]:
    """
    Scans the input text against the skills taxonomy and extracts matched skills.
    
    Returns a dictionary grouped by categories (e.g., 'Programming', 'Cloud').
    """
    if not text:
        return {category: [] for category in SKILLS_TAXONOMY.keys()}
        
    extracted = {}
    normalized_text = text.lower()

    for category, skills_dict in SKILLS_TAXONOMY.items():
        matched_in_category = []
        for skill_name, patterns in skills_dict.items():
            # Check if any regex pattern for the skill matches
            for pattern in patterns:
                if re.search(pattern, normalized_text):
                    matched_in_category.append(skill_name)
                    break  # Found match for this skill, move to the next skill
        extracted[category] = sorted(list(set(matched_in_category)))
        
    return extracted

def get_flat_skills(skills_dict: Dict[str, List[str]]) -> Set[str]:
    """
    Converts a categorized skills dictionary into a flat set of skill names.
    """
    flat = set()
    for skills in skills_dict.values():
        flat.update(skills)
    return flat

def compare_skills(candidate_text: str, jd_text: str) -> Dict[str, any]:
    """
    Extracts and compares skills between candidate resume text and job description text.
    
    Returns:
        dict: A dictionary containing:
            - "candidate_skills" (dict): Categorized candidate skills.
            - "jd_skills" (dict): Categorized job description skills.
            - "matched_skills" (list): Skills in both.
            - "missing_skills" (list): Skills in JD but missing in Candidate.
            - "skill_match_score" (float): Score between 0.0 and 1.0.
    """
    candidate_skills_dict = extract_skills_from_text(candidate_text)
    jd_skills_dict = extract_skills_from_text(jd_text)
    
    candidate_flat = get_flat_skills(candidate_skills_dict)
    jd_flat = get_flat_skills(jd_skills_dict)
    
    # Calculate overlap
    if not jd_flat:
        # If no skills are defined in the JD, default to 100% skill match (or 0% depending on design)
        # We will return 1.0 (100%) but empty lists to avoid divide by zero.
        matched = []
        missing = []
        score = 1.0
    else:
        matched = sorted(list(candidate_flat.intersection(jd_flat)))
        missing = sorted(list(jd_flat.difference(candidate_flat)))
        score = len(matched) / len(jd_flat)
        
    return {
        "candidate_skills": candidate_skills_dict,
        "jd_skills": jd_skills_dict,
        "matched_skills": matched,
        "missing_skills": missing,
        "skill_match_score": score
    }
