import re
import os
import pandas as pd
from typing import Dict, List, Any
from utils.skill_extractor import compare_skills

# Configurable Weights for ranking algorithm
DEFAULT_WEIGHTS = {
    "semantic": 0.70,
    "skill": 0.20,
    "experience": 0.10
}

# Experience keywords for the Experience Relevance Engine
EXPERIENCE_PATTERNS = {
    "internship": [
        r"\bintern\b", r"\binternship\b", r"\bco-op\b", r"\btrainee\b", r"\bplacement\b"
    ],
    "ai_ml": [
        r"\bmachine learning\b", r"\bdeep learning\b", r"\bdata scientist\b", r"\bdata science\b",
        r"\bai engineer\b", r"\bartificial intelligence\b", r"\bnlp\b", r"\bcomputer vision\b", 
        r"\bneural network\b", r"\bpytorch\b", r"\btensorflow\b", r"\bscikit-learn\b", 
        r"\breinforcement learning\b", r"\bgenerative ai\b", r"\bllm\b"
    ],
    "cloud": [
        r"\baws\b", r"\bamazon web services\b", r"\bazure\b", r"\bgcp\b", r"\bgoogle cloud\b", 
        r"\bcloud engineer\b", r"\bcloud architect\b", r"\bdevops\b", r"\bdocker\b", 
        r"\bkubernetes\b", r"\bec2\b", r"\bs3\b"
    ],
    "software_dev": [
        r"\bsoftware engineer\b", r"\bsoftware developer\b", r"\bdeveloper\b", r"\bprogrammer\b",
        r"\bfull stack\b", r"\bbackend\b", r"\bfrontend\b", r"\bsystems engineer\b", 
        r"\bapplication developer\b", r"\bswe\b"
    ]
}

def extract_candidate_name(text: str, file_name: str) -> str:
    """
    Attempts to extract the candidate's name.
    1. Looks at the first few lines of the resume text for typical name patterns.
    2. Falls back to parsing the file name (removing path and extension, and formatting).
    """
    # Fallback name from file name
    base_name = os.path.basename(file_name)
    name_w_ext, _ = os.path.splitext(base_name)
    # Clean up name from file (e.g., "John_Doe_Resume" -> "John Doe")
    cleaned_file_name = name_w_ext.replace("_", " ").replace("-", " ").title()
    # Remove words like "Resume", "CV", "Updated"
    cleaned_file_name = re.sub(r"\b(Resume|Cv|Updated|Latest|Profile|Bio|202[0-9])\b", "", cleaned_file_name, flags=re.IGNORECASE).strip()
    
    # Try parsing text lines
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    if lines:
        # Check first 3 lines
        for line in lines[:3]:
            # A typical name has 2 or 3 words, starts with capital letters, no numbers, and is short
            if re.match(r"^[A-Z][a-z]+(\s+[A-Z][a-z]+){1,2}$", line):
                # Ensure it's not a common header like "Curriculum Vitae"
                if line.lower() not in ["curriculum vitae", "resume", "summary", "contact info", "work experience"]:
                    return line
                    
    # Return formatted file name if text parsing was inconclusive
    return cleaned_file_name if cleaned_file_name else "Unknown Candidate"

def calculate_experience_relevance(text: str) -> Dict[str, Any]:
    """
    Analyzes resume text to evaluate relevance across 4 categories:
    - Internship Experience
    - AI/ML Experience
    - Cloud Experience
    - Software Development Experience
    
    Returns a dictionary with category presence (bool) and a total score (0.0 to 1.0).
    """
    if not text:
        return {
            "internship": False,
            "ai_ml": False,
            "cloud": False,
            "software_dev": False,
            "score": 0.0
        }
        
    normalized_text = text.lower()
    matches = {}
    total_categories = len(EXPERIENCE_PATTERNS)
    matched_categories_count = 0
    
    for category, patterns in EXPERIENCE_PATTERNS.items():
        matched = False
        for pattern in patterns:
            if re.search(pattern, normalized_text):
                matched = True
                break
        matches[category] = matched
        if matched:
            matched_categories_count += 1
            
    # Calculate score: each category represents 25% of the total experience score
    experience_score = matched_categories_count / total_categories
    matches["score"] = float(experience_score)
    
    return matches

def rank_candidates(
    candidates: List[Dict[str, Any]], 
    jd_text: str, 
    weights: Dict[str, float] = None
) -> List[Dict[str, Any]]:
    """
    Ranks a list of candidates against a job description.
    
    Each candidate dictionary should contain:
        - "text" (str): The raw extracted text of the resume.
        - "file_name" (str): The name of the file.
        - "semantic_score" (float): Pre-calculated similarity score.
        
    Weights dictionary keys: "semantic", "skill", "experience".
    If weights sum is not 1.0, they are normalized.
    
    Returns:
        List[Dict[str, Any]]: List of ranked candidate dictionaries containing matching analytics.
    """
    if not weights:
        weights = DEFAULT_WEIGHTS
        
    # Normalize weights to ensure they sum to 1.0
    total_w = sum(weights.values())
    w_sem = weights.get("semantic", 0.70) / total_w
    w_skl = weights.get("skill", 0.20) / total_w
    w_exp = weights.get("experience", 0.10) / total_w
    
    ranked_list = []
    
    for cand in candidates:
        text = cand.get("text", "")
        file_name = cand.get("file_name", "")
        semantic_score = cand.get("semantic_score", 0.0) # Cosine similarity score (0.0 to 1.0)
        
        # 1. Extract Candidate Name
        name = extract_candidate_name(text, file_name)
        
        # 2. Extract and Compare Skills
        skills_comparison = compare_skills(text, jd_text)
        skill_score = skills_comparison["skill_match_score"]
        
        # 3. Calculate Experience Relevance
        exp_relevance = calculate_experience_relevance(text)
        experience_score = exp_relevance["score"]
        
        # 4. Calculate Final Weighted Score
        final_score = (w_sem * semantic_score) + (w_skl * skill_score) + (w_exp * experience_score)
        
        # Build candidate record
        cand_record = {
            "name": name,
            "file_name": file_name,
            "semantic_score": round(semantic_score, 4),
            "skill_score": round(skill_score, 4),
            "experience_score": round(experience_score, 4),
            "final_score": round(final_score, 4),
            "matched_skills": skills_comparison["matched_skills"],
            "missing_skills": skills_comparison["missing_skills"],
            "candidate_skills": skills_comparison["candidate_skills"],
            "jd_skills": skills_comparison["jd_skills"],
            "experience_breakdown": exp_relevance,
            "text": text
        }
        ranked_list.append(cand_record)
        
    # Sort candidates by final_score in descending order
    ranked_list.sort(key=lambda x: x["final_score"], reverse=True)
    
    # Assign Rank
    for idx, cand_record in enumerate(ranked_list):
        cand_record["rank"] = idx + 1
        
    return ranked_list
