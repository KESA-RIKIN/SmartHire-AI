from typing import Dict, List, Any

# A detailed knowledge graph mapping skills to specific courses, projects, and learning resources
LEARNING_RESOURCES_DB = {
    # --- Programming ---
    "Python": {
        "courses": [
            {"title": "Python for Data Science and Machine Learning", "platform": "Udemy/Coursera"},
            {"title": "Advanced Python Programming Masterclass", "platform": "Educative.io"}
        ],
        "projects": [
            "Build an automated data pipeline using pandas and SQLAlchemy.",
            "Develop a robust CLI tool with argument parsing and structured logging."
        ],
        "documentation": "https://docs.python.org/3/"
    },
    "Java": {
        "courses": [
            {"title": "Java Programming Masterclass for Software Developers", "platform": "Udemy"},
            {"title": "Object-Oriented Programming in Java", "platform": "Coursera (UC San Diego)"}
        ],
        "projects": [
            "Implement a multi-threaded web crawler with connection pooling.",
            "Design a RESTful API backend using Spring Boot and Hibernate."
        ],
        "documentation": "https://docs.oracle.com/en/java/"
    },
    "C++": {
        "courses": [
            {"title": "Beginning C++ Programming - From Beginner to Beyond", "platform": "Udemy"},
            {"title": "C++ Nanodegree Program", "platform": "Udacity"}
        ],
        "projects": [
            "Create a high-performance memory allocator in C++17.",
            "Build a 2D game engine using SDL2 or SFML, implementing custom physics."
        ],
        "documentation": "https://en.cppreference.com/"
    },
    "JavaScript": {
        "courses": [
            {"title": "The Complete JavaScript Course: From Zero to Expert", "platform": "Udemy"},
            {"title": "JavaScript: The Hard Parts", "platform": "Frontend Masters"}
        ],
        "projects": [
            "Develop an asynchronous state-management engine for single-page applications.",
            "Build a real-time collaborative whiteboarding app using WebSockets."
        ],
        "documentation": "https://developer.mozilla.org/en-US/docs/Web/JavaScript"
    },
    "TypeScript": {
        "courses": [
            {"title": "TypeScript Design Patterns & Clean Code", "platform": "Frontend Masters"},
            {"title": "Understanding TypeScript - 2024 Edition", "platform": "Udemy"}
        ],
        "projects": [
            "Build a type-safe API client framework with automated validation.",
            "Refactor a large vanilla JS repository to strict-mode TypeScript."
        ],
        "documentation": "https://www.typescriptlang.org/docs/"
    },
    # --- Cloud ---
    "AWS": {
        "courses": [
            {"title": "AWS Certified Solutions Architect - Associate", "platform": "Adrian Cantrill / Stephane Maarek"},
            {"title": "AWS Cloud Technical Essentials", "platform": "Coursera (AWS)"}
        ],
        "projects": [
            "Deploy a serverless REST API using AWS Lambda, API Gateway, and DynamoDB via AWS SAM.",
            "Configure a secure, multi-tier VPC network housing web and database servers."
        ],
        "documentation": "https://docs.aws.amazon.com/"
    },
    "Azure": {
        "courses": [
            {"title": "AZ-204: Developing Solutions for Microsoft Azure", "platform": "Scott Duffy (Udemy)"},
            {"title": "Azure Fundamentals (AZ-900) Learning Paths", "platform": "Microsoft Learn"}
        ],
        "projects": [
            "Build and deploy a scalable microservices architecture using Azure Container Apps.",
            "Implement automated data pipelines using Azure Data Factory and Blob Storage."
        ],
        "documentation": "https://learn.microsoft.com/en-us/azure/"
    },
    "GCP": {
        "courses": [
            {"title": "Google Cloud Associate Cloud Engineer Course", "platform": "Coursera"},
            {"title": "GCP Cloud Architect Learning Path", "platform": "Google Cloud Skills Boost"}
        ],
        "projects": [
            "Deploy a load-balanced auto-scaling compute cluster on Google Compute Engine.",
            "Configure a BigQuery data warehouse and connect it to a Looker Studio interactive dashboard."
        ],
        "documentation": "https://cloud.google.com/docs"
    },
    # --- ML/AI ---
    "TensorFlow": {
        "courses": [
            {"title": "Deep Learning Specialization (featuring TensorFlow)", "platform": "DeepLearning.AI (Andrew Ng)"},
            {"title": "TensorFlow Developer Professional Certificate", "platform": "Coursera (Google)"}
        ],
        "projects": [
            "Train and deploy a Convolutional Neural Network (CNN) for image classification using TensorFlow Serving.",
            "Build a sequence-to-sequence language translator using LSTMs and Attention Mechanisms."
        ],
        "documentation": "https://www.tensorflow.org/api_docs"
    },
    "PyTorch": {
        "courses": [
            {"title": "PyTorch for Deep Learning Bootcamp: Fit a Model", "platform": "Zero To Mastery"},
            {"title": "Deep Learning with PyTorch: Zero to GANs", "platform": "Jovian.ai"}
        ],
        "projects": [
            "Fine-tune a Hugging Face Transformer model (e.g., BERT/RoBERTa) for sentiment classification using PyTorch.",
            "Develop an Object Detection system utilizing YOLO or Faster R-CNN on custom-labeled image sets."
        ],
        "documentation": "https://pytorch.org/docs/stable/index.html"
    },
    "Scikit-learn": {
        "courses": [
            {"title": "Machine Learning with Python: A Practical Introduction", "platform": "IBM / Coursera"},
            {"title": "Applied Machine Learning in Python", "platform": "University of Michigan / Coursera"}
        ],
        "projects": [
            "Create a full ML pipeline with data imputation, scaling, PCA, and hyperparameter tuning using GridSearchCV.",
            "Train and evaluate a collection of ensemble models (Random Forest, Gradient Boosting) for churn prediction."
        ],
        "documentation": "https://scikit-learn.org/stable/"
    },
    "NLP": {
        "courses": [
            {"title": "Natural Language Processing Specialization", "platform": "DeepLearning.AI"},
            {"title": "Hugging Face NLP Course", "platform": "Hugging Face (Free)"}
        ],
        "projects": [
            "Build an intelligent Retrieval-Augmented Generation (RAG) chatbot using LangChain and a Vector Database.",
            "Design an automated resume keyword summarizer and thematic topic modeler using LDA and BERTopic."
        ],
        "documentation": "https://huggingface.co/docs"
    },
    "Computer Vision": {
        "courses": [
            {"title": "Introduction to Computer Vision and Image Processing", "platform": "Coursera"},
            {"title": "Advanced Computer Vision with Python", "platform": "OpenCV University"}
        ],
        "projects": [
            "Develop a real-time facial recognition and expression mapping engine using OpenCV and PyTorch.",
            "Build an automated optical character recognition (OCR) pipeline to parse details from printed invoices."
        ],
        "documentation": "https://docs.opencv.org/"
    },
    # --- Databases ---
    "MySQL": {
        "courses": [
            {"title": "The Ultimate MySQL Bootcamp: Go from SQL Beginner to Expert", "platform": "Udemy"},
            {"title": "Database Design and Relational Modeling", "platform": "Coursera"}
        ],
        "projects": [
            "Design and normalize (3NF) a database schema for an e-commerce platform.",
            "Write and profile complex multi-table joins, CTEs, and window functions to optimize query performance."
        ],
        "documentation": "https://dev.mysql.com/doc/"
    },
    "PostgreSQL": {
        "courses": [
            {"title": "SQL and PostgreSQL: The Complete Developer's Guide", "platform": "Udemy"},
            {"title": "PostgreSQL: Advanced Server Programming", "platform": "LinkedIn Learning"}
        ],
        "projects": [
            "Build a high-throughput API backend leveraging PostgreSQL JSONB fields and index optimizations (GIN/GiST).",
            "Configure master-slave replication and database partitioning for a high-traffic logging service."
        ],
        "documentation": "https://www.postgresql.org/docs/"
    },
    "MongoDB": {
        "courses": [
            {"title": "MongoDB - The Complete Developer's Guide 2024", "platform": "Academind (Udemy)"},
            {"title": "MongoDB University: M001 MongoDB Basics", "platform": "MongoDB Inc."}
        ],
        "projects": [
            "Design a flexible document database schema for a content management system featuring nested comments.",
            "Write highly optimized aggregation pipelines to compute complex real-time business statistics."
        ],
        "documentation": "https://www.mongodb.com/docs/"
    },
    # --- DevOps ---
    "Docker": {
        "courses": [
            {"title": "Docker Fundamentals & Containerization Basics", "platform": "Docker Inc."},
            {"title": "Docker & Kubernetes: The Practical Guide", "platform": "Academind (Udemy)"}
        ],
        "projects": [
            "Containerize a multi-service web application (FastAPI, React, Redis) using Docker Compose for local development.",
            "Write a highly optimized, multi-stage Dockerfile to deploy a production-ready ML model endpoint with minimal size."
        ],
        "documentation": "https://docs.docker.com/"
    },
    "Kubernetes": {
        "courses": [
            {"title": "Certified Kubernetes Administrator (CKA) Course", "platform": "KodeKloud / Mumshad Mannambeth"},
            {"title": "Kubernetes for Developers", "platform": "EdX / Linux Foundation"}
        ],
        "projects": [
            "Deploy a microservices application on a local Minikube cluster, managing deployments, services, and ingress.",
            "Implement horizontal pod autoscaling (HPA) and custom readiness/liveness probes for a stateful model pipeline."
        ],
        "documentation": "https://kubernetes.io/docs/home/"
    },
    "Git": {
        "courses": [
            {"title": "Git & GitHub Complete Masterclass", "platform": "Udemy"},
            {"title": "Version Control with Git", "platform": "Coursera (Atlassian)"}
        ],
        "projects": [
            "Configure a full GitHub Actions CI/CD workflow that runs pre-commit hooks, unit tests, and formats code automatically.",
            "Create a branching strategy demonstration showcasing clean interactive rebasing and merge conflict resolution."
        ],
        "documentation": "https://git-scm.com/doc"
    }
}

def generate_recommendations(missing_skills: List[str]) -> Dict[str, Any]:
    """
    Acts as a Recommender System for candidate upskilling.
    
    Given a list of missing skills, it queries the learning resource database 
    and returns a structured package of courses, projects, and reference materials.
    """
    if not missing_skills:
        return {
            "has_gaps": False,
            "message": "Perfect Skill Alignment! The candidate possess all target skills identified in the Job Description.",
            "recommendations": {}
        }
        
    recommendations = {}
    for skill in missing_skills:
        # Check if the skill matches in our taxonomy database (ignoring case)
        matched_key = None
        for key in LEARNING_RESOURCES_DB.keys():
            if key.lower() == skill.lower():
                matched_key = key
                break
                
        if matched_key:
            recommendations[matched_key] = LEARNING_RESOURCES_DB[matched_key]
        else:
            # Fallback placeholder recommendation for custom skills not in taxonomy
            recommendations[skill] = {
                "courses": [
                    {"title": f"Introductory Guide to {skill}", "platform": "Web Search / YouTube"},
                    {"title": f"Mastering {skill} Fundamentals", "platform": "Udemy"}
                ],
                "projects": [
                    f"Create a hands-on sandbox application implementing {skill}.",
                    f"Integrate {skill} into an existing open-source project to solve a concrete task."
                ],
                "documentation": f"https://www.google.com/search?q={skill}+official+documentation"
            }
            
    return {
        "has_gaps": True,
        "message": f"Identified {len(recommendations)} skill gaps. Generating targeted learning paths and projects.",
        "recommendations": recommendations
    }
