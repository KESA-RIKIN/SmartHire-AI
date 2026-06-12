SAMPLE_JDS = {
    "AI Engineer": (
        "We are looking for an AI Engineer to join our team. The ideal candidate has strong skills in "
        "Python and PyTorch. Experience with cloud platforms like AWS or GCP is highly desirable. "
        "Familiarity with databases like MySQL or MongoDB and DevOps tools like Docker, Kubernetes, and Git is preferred."
    ),
    "Software Developer": (
        "Seeking a Software Developer proficient in Java and TypeScript. The candidate should be experienced in "
        "PostgreSQL databases and cloud infrastructure using Azure. DevOps skills including Git and Docker are required."
    ),
    "Cloud Solutions Architect": (
        "We need a Cloud Solutions Architect to design scalable, secure cloud networks on AWS and GCP. "
        "Must be expert in DevOps automation using Docker and Kubernetes, and version control via Git. "
        "Familiarity with Python scripting and PostgreSQL is a plus."
    ),
    "Data Scientist": (
        "Looking for a Data Scientist to build predictive models using Scikit-learn, TensorFlow, and Python. "
        "Skills in SQL databases (PostgreSQL/MySQL), cloud services (AWS), and NLP are required."
    )
}

SAMPLE_CANDIDATES = [
    {
        "name": "Alice Vance",
        "file_name": "Alice_Vance_AI_Engineer_CV.pdf",
        "semantic_score": 0.854,
        "skill_score": 0.7778,
        "experience_score": 1.0,
        "final_score": 0.8533,
        "matched_skills": ["Git", "GCP", "MongoDB", "PyTorch", "Python", "Docker", "Kubernetes"],
        "missing_skills": ["AWS", "MySQL"],
        "candidate_skills": {
            "Programming": ["Python"],
            "Cloud": ["GCP"],
            "ML": ["PyTorch"],
            "Databases": ["MongoDB"],
            "DevOps": ["Docker", "Kubernetes", "Git"]
        },
        "jd_skills": {
            "Programming": ["Python"],
            "Cloud": ["AWS", "GCP"],
            "ML": ["PyTorch"],
            "Databases": ["MySQL", "MongoDB"],
            "DevOps": ["Docker", "Kubernetes", "Git"]
        },
        "experience_breakdown": {
            "internship": True,
            "ai_ml": True,
            "cloud": True,
            "software_dev": True,
            "score": 1.0
        },
        "text": (
            "Alice Vance\nEmail: alice.vance@email.com\n"
            "AI Engineer Intern at Google Cloud. Experience building deep learning models in PyTorch. "
            "Automated training deployments using Docker and Kubernetes. Proficient in Python, Git, and GCP. "
            "Maintained MongoDB schemas for large NLP datasets."
        )
    },
    {
        "name": "Bob Miller",
        "file_name": "Bob_Miller_Cloud_Resume.pdf",
        "semantic_score": 0.712,
        "skill_score": 0.6667,
        "experience_score": 0.75,
        "final_score": 0.7067,
        "matched_skills": ["AWS", "Docker", "Git", "Kubernetes", "Python", "MySQL"],
        "missing_skills": ["GCP", "PyTorch", "MongoDB"],
        "candidate_skills": {
            "Programming": ["Python"],
            "Cloud": ["AWS"],
            "ML": [],
            "Databases": ["MySQL"],
            "DevOps": ["Docker", "Kubernetes", "Git"]
        },
        "jd_skills": {
            "Programming": ["Python"],
            "Cloud": ["AWS", "GCP"],
            "ML": ["PyTorch"],
            "Databases": ["MySQL", "MongoDB"],
            "DevOps": ["Docker", "Kubernetes", "Git"]
        },
        "experience_breakdown": {
            "internship": False,
            "ai_ml": False,
            "cloud": True,
            "software_dev": True,
            "score": 0.75
        },
        "text": (
            "Bob Miller\nEmail: bob.miller@email.com\n"
            "Senior Infrastructure Developer. Expert in AWS networking and container orchestration. "
            "Built CI/CD pipelines utilizing Docker and Kubernetes. Automated tasks with Python scripts. "
            "Managed relational databases on MySQL. Version control via Git."
        )
    },
    {
        "name": "Charlie Smith",
        "file_name": "Charlie_Smith_Developer.pdf",
        "semantic_score": 0.584,
        "skill_score": 0.4444,
        "experience_score": 0.50,
        "final_score": 0.5478,
        "matched_skills": ["Git", "Python", "MySQL", "Docker"],
        "missing_skills": ["AWS", "GCP", "PyTorch", "MongoDB", "Kubernetes"],
        "candidate_skills": {
            "Programming": ["Python"],
            "Cloud": [],
            "ML": [],
            "Databases": ["MySQL"],
            "DevOps": ["Docker", "Git"]
        },
        "jd_skills": {
            "Programming": ["Python"],
            "Cloud": ["AWS", "GCP"],
            "ML": ["PyTorch"],
            "Databases": ["MySQL", "MongoDB"],
            "DevOps": ["Docker", "Kubernetes", "Git"]
        },
        "experience_breakdown": {
            "internship": False,
            "ai_ml": False,
            "cloud": False,
            "software_dev": True,
            "score": 0.50
        },
        "text": (
            "Charlie Smith\nEmail: charlie@email.com\n"
            "Junior Software Engineer. Focus on Python backend scripts and MySQL databases. "
            "Maintained basic Git repositories and Docker environments for development work."
        )
    }
]
