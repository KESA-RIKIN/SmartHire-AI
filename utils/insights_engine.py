from typing import Dict, List, Any
import numpy as np

def generate_explainability_narrative(candidate: Dict[str, Any]) -> str:
    """
    Generates a clear, human-readable Explainable AI (XAI) explanation for why 
    the candidate is ranked at their specific position.
    """
    name = candidate.get("name", "Candidate")
    rank = candidate.get("rank", 0)
    final_score = candidate.get("final_score", 0.0) * 100
    semantic_score = candidate.get("semantic_score", 0.0) * 100
    skill_score = candidate.get("skill_score", 0.0) * 100
    experience_score = candidate.get("experience_score", 0.0) * 100
    
    matched_skills = candidate.get("matched_skills", [])
    missing_skills = candidate.get("missing_skills", [])
    
    exp_breakdown = candidate.get("experience_breakdown", {})
    matched_exp = [cat.replace("_", " ").title() for cat, val in exp_breakdown.items() if val and cat != "score"]
    
    # Construct explanation components
    narrative = f"### Explainable AI (XAI) - Rank #{rank} Alignment\n\n"
    narrative += f"**{name}** achieved a **Final Fit Score of {final_score:.1f}%**, placing them at **Rank #{rank}**.\n\n"
    
    # 1. Semantic Overlap explanation
    if semantic_score >= 75.0:
        narrative += f"• **Strong Semantic Alignment ({semantic_score:.1f}%):** The candidate's resume content exhibits highly relevant language, vocabulary, and context matching the target job description.\n"
    elif semantic_score >= 50.0:
        narrative += f"• **Moderate Semantic Alignment ({semantic_score:.1f}%):** The resume reflects general familiarity with the role requirements but lacks depth in some core technical descriptions.\n"
    else:
        narrative += f"• **Weak Semantic Alignment ({semantic_score:.1f}%):** Significant disconnect in vocabulary and core terminology between the resume and the job description.\n"
        
    # 2. Skill Overlap explanation
    total_jd_skills = len(matched_skills) + len(missing_skills)
    if total_jd_skills > 0:
        narrative += f"• **Technical Skill Match ({skill_score:.1f}%):** The candidate matched {len(matched_skills)} out of {total_jd_skills} identified skills from the job description. "
        if matched_skills:
            narrative += f"Demonstrates proficiency in: *{', '.join(matched_skills[:5])}*{' and others' if len(matched_skills) > 5 else ''}. "
        if missing_skills:
            narrative += f"Areas for development include: *{', '.join(missing_skills[:3])}*."
        narrative += "\n"
    else:
        narrative += f"• **Technical Skill Match (N/A):** No specific target skills were defined in the job description for direct matching.\n"

    # 3. Experience Relevance explanation
    if experience_score >= 75.0:
        narrative += f"• **Outstanding Experience Profile ({experience_score:.1f}%):** Multiple industry-relevant dimensions detected, including: *{', '.join(matched_exp)}*.\n"
    elif experience_score >= 50.0:
        narrative += f"• **Solid Experience Profile ({experience_score:.1f}%):** Strong matches in key areas such as: *{', '.join(matched_exp)}*.\n"
    elif experience_score > 0.0:
        narrative += f"• **Emerging Experience Profile ({experience_score:.1f}%):** Detected basic alignment in: *{', '.join(matched_exp)}*. Potential entry-level or transitioning candidate.\n"
    else:
        narrative += f"• **No Experience Alignment (0.0%):** None of the key experience categories (Internship, AI/ML, Cloud, Software Dev) were explicitly matched in the resume text.\n"
        
    return narrative

def generate_candidate_insights(candidate: Dict[str, Any]) -> Dict[str, Any]:
    """
    Computes hiring recommendations, strengths, gaps, risk assessments, 
    and summaries for a candidate.
    
    Returns:
        dict: A dictionary containing candidate insights.
    """
    final_score = candidate.get("final_score", 0.0)
    semantic_score = candidate.get("semantic_score", 0.0)
    skill_score = candidate.get("skill_score", 0.0)
    experience_score = candidate.get("experience_score", 0.0)
    
    matched_skills = candidate.get("matched_skills", [])
    missing_skills = candidate.get("missing_skills", [])
    
    exp_breakdown = candidate.get("experience_breakdown", {})
    
    # 1. Hiring Recommendation
    if final_score >= 0.80:
        rec = "Strong Buy (Proceed to Interview)"
        rec_color = "green"
    elif final_score >= 0.60:
        rec = "Recommended (Screen with Recruiter)"
        rec_color = "blue"
    elif final_score >= 0.45:
        rec = "Borderline (Check Technical Gaps)"
        rec_color = "orange"
    else:
        rec = "Not Recommended"
        rec_color = "red"
        
    # 2. Risk Assessment
    risk_factors = []
    
    # Risk Factor: Missing critical skills
    if len(missing_skills) > 3:
        risk_factors.append(f"Missing {len(missing_skills)} key technical skills specified in the JD.")
    # Risk Factor: Low experience score
    if experience_score < 0.25:
        risk_factors.append("Minimal experience alignment across Software, AI/ML, or Cloud tracks.")
    # Risk Factor: No internship detected (for junior or student target roles)
    if not exp_breakdown.get("internship", False) and experience_score < 0.50:
        risk_factors.append("No standard internship or industry placement experience found.")
    # Risk Factor: Semantic mismatch
    if semantic_score < 0.50:
        risk_factors.append("Low contextual alignment with the role; resume might be tailored for a different path.")
        
    if not risk_factors:
        risk_level = "Low"
        risk_explanation = "Candidate matches all technical, contextual, and experience criteria exceptionally well."
    elif len(risk_factors) <= 2:
        risk_level = "Medium"
        risk_explanation = " / ".join(risk_factors)
    else:
        risk_level = "High"
        risk_explanation = "Multiple technical gaps and low semantic alignment: " + " & ".join(risk_factors[:3])
        
    # 3. Strengths (Reasons)
    strengths = []
    if semantic_score >= 0.70:
        strengths.append("High semantic similarity to the Job Description, demonstrating a strong match in background details.")
    if len(matched_skills) >= 3:
        strengths.append(f"Proficient in key requested technologies: {', '.join(matched_skills[:4])}.")
    if exp_breakdown.get("ai_ml", False):
        strengths.append("Hands-on AI/ML engineering keywords and concepts detected.")
    if exp_breakdown.get("cloud", False):
        strengths.append("Demonstrated familiarity with Cloud architectures (AWS/Azure/GCP) or DevOps.")
    if exp_breakdown.get("software_dev", False):
        strengths.append("Strong Software Engineering / Application Development foundation.")
    if exp_breakdown.get("internship", False):
        strengths.append("Prior internship / co-op industry experience verified.")
        
    if not strengths:
        strengths.append("General technical terms present.")
        
    # 4. Gaps
    gaps = []
    if missing_skills:
        gaps.append(f"Missing key skills: {', '.join(missing_skills[:4])}.")
    for exp_type, present in exp_breakdown.items():
        if exp_type != "score" and not present:
            gaps.append(f"No explicit {exp_type.replace('_', ' ').title()} experience detected.")
            
    if not gaps:
        gaps.append("None identified.")
        
    # 5. Top Candidate Summary
    name = candidate.get("name", "Candidate")
    summary = (
        f"{name} is evaluated as a '{rec}' candidate with a final fit rating of {final_score*100:.1f}%. "
        f"They demonstrate capability in {', '.join(matched_skills[:3]) if matched_skills else 'general technical areas'} "
        f"and show {risk_level.lower()} operational risk. "
    )
    if matched_exp := [k.replace("_", " ").title() for k, v in exp_breakdown.items() if v and k != "score"]:
        summary += f"Their experience aligns with: {', '.join(matched_exp)}."
    else:
        summary += "No clear specialized track was detected in the text."
        
    # 6. Explainability Narrative
    xai_narrative = generate_explainability_narrative(candidate)
    
    return {
        "fit_score_percent": round(final_score * 100, 1),
        "hiring_recommendation": rec,
        "recommendation_color": rec_color,
        "strengths": strengths,
        "gaps": gaps,
        "risk_level": risk_level,
        "risk_explanation": risk_explanation,
        "summary": summary,
        "xai_narrative": xai_narrative
    }
