from typing import List, Dict

# Complete question database mapped to taxonomy skills
QUESTION_BANK = {
    # --- Programming ---
    "Python": [
        "Explain the difference between list comprehensions and generator expressions in Python. When would you choose one over the other?",
        "What is the GIL (Global Interpreter Lock) in Python? How does it affect CPU-bound vs. I/O-bound multi-threaded applications?",
        "Explain the difference between deep copy and shallow copy. How does Python manage reference counting for memory cleanups?"
    ],
    "Java": [
        "What is the difference between HashMap, Hashtable, and ConcurrentHashMap in Java? When should you use ConcurrentHashMap?",
        "Explain the Java Virtual Machine (JVM) memory model. What are the differences between the Heap and Stack?",
        "How do garbage collectors like G1GC and ZGC work in modern Java to minimize stop-the-world pauses?"
    ],
    "C++": [
        "What are smart pointers in C++11 (unique_ptr, shared_ptr, weak_ptr)? How do they prevent memory leaks and circular dependencies?",
        "Explain virtual functions and the vtable mechanism in C++. How does runtime polymorphism work under the hood?",
        "What is Move Semantics and Rvalue reference (&&) in C++? How does it improve performance?"
    ],
    "JavaScript": [
        "Explain the event loop, callback queue, and microtask queue in JavaScript. How are promises scheduled?",
        "What is the difference between '==' and '===' in JavaScript? Explain the concept of type coercion.",
        "What are closures in JavaScript? Provide a real-world use case for closures in module patterns."
    ],
    "TypeScript": [
        "What is the difference between an Interface and a Type Alias in TypeScript? When would you use one over the other?",
        "Explain utility types in TypeScript, such as Partial, Pick, Record, and Omit.",
        "How does TypeScript's type narrowing and structural typing work under the hood?"
    ],
    # --- Cloud ---
    "AWS": [
        "How would you deploy, scale, and monitor a containerized Machine Learning model endpoint on AWS?",
        "Explain the AWS Shared Responsibility Model. What is the difference between security 'of' the cloud and security 'in' the cloud?",
        "How do IAM Roles differ from IAM Users? Why is it a best practice to use IAM Roles for EC2/ECS tasks instead of API keys?"
    ],
    "Azure": [
        "Explain the difference between Azure App Services, Azure Container Apps, and Azure Kubernetes Service (AKS).",
        "How does Azure Active Directory (Microsoft Entra ID) handle authentication and authorization for enterprise multi-tenant apps?",
        "How do you implement data redundancy and failover using Azure SQL Database or Cosmos DB?"
    ],
    "GCP": [
        "Describe Google Cloud's BigQuery architecture. How does it separate storage and compute to enable fast SQL queries on petabytes?",
        "How do you configure and secure a Google Kubernetes Engine (GKE) autopilot cluster for production?",
        "What is Vertex AI on GCP, and how does it streamline ML pipelines from training to deployment?"
    ],
    # --- ML/AI ---
    "TensorFlow": [
        "What is the difference between Eager Execution and Graph Execution in TensorFlow? How does @tf.function speed up runs?",
        "Explain how you would write a custom training loop in TensorFlow using tf.GradientTape.",
        "How do you optimize a large TensorFlow model for inference deployment using Quantization and TF Lite?"
    ],
    "PyTorch": [
        "Explain how PyTorch's autograd engine works. What exactly does calling loss.backward() do, and when should you call optimizer.zero_grad()?",
        "What is the purpose of model.eval() and 'with torch.no_grad():' when evaluating a model in PyTorch?",
        "How does PyTorch's DistributedDataParallel (DDP) handle multi-GPU training compared to DataParallel (DP)?"
    ],
    "Scikit-learn": [
        "Explain the bias-variance tradeoff. How does tuning hyper-parameters in Scikit-Learn's RandomForestClassifier affect this?",
        "Describe L1 (Lasso) vs. L2 (Ridge) regularization. What is the geometric reason why L1 regularization leads to weight sparsity?",
        "What is the difference between fit(), transform(), and fit_transform() in Scikit-Learn transformers? Give an example."
    ],
    "NLP": [
        "Explain the self-attention mechanism in Transformer models. How does it resolve the long-term dependency limits of LSTMs?",
        "What is the difference between BERT (masked language modeling) and GPT (autoregressive causal language modeling)?",
        "Describe how a vector-database and dense embeddings are used together to implement Retrieval-Augmented Generation (RAG)."
    ],
    "Computer Vision": [
        "What is the role of convolution, pooling, and fully connected layers in a CNN (Convolutional Neural Network)?",
        "Explain the difference between object detection (e.g., YOLO) and semantic segmentation (e.g., U-Net).",
        "How do data augmentation techniques (random crops, color jitter, rotations) help prevent overfitting in vision models?"
    ],
    # --- Databases ---
    "MySQL": [
        "What is the difference between clustered and non-clustered indexes in MySQL (InnoDB engine)? How do they impact search speed?",
        "Explain the ACID properties of database transactions. How does MySQL ensure Isolation using locking mechanisms?",
        "How would you optimize a slow-running MySQL query containing multiple nested subqueries and joins?"
    ],
    "PostgreSQL": [
        "What is the difference between B-Tree, GIN, and GiST indexes in PostgreSQL? In what scenarios would you use a GIN index?",
        "Explain PostgreSQL MVCC (Multi-Version Concurrency Control). What is the purpose of the VACUUM command?",
        "How does PostgreSQL handle JSONB columns, and how does it compare to a NoSQL database like MongoDB for JSON storage?"
    ],
    "MongoDB": [
        "Explain the difference between SQL schemas and MongoDB document schemas. When is a denormalized schema preferred in MongoDB?",
        "How does MongoDB's replication (Replica Sets) differ from sharding? When does a cluster need sharding?",
        "How does the MongoDB Aggregation Framework work? Describe the stages ($match, $group, $lookup, $project) in a pipeline."
    ],
    # --- DevOps ---
    "Docker": [
        "Explain the difference between a Docker image and a Docker container. How does Docker implement layer caching?",
        "How do you design a secure, production-grade Dockerfile for an ML model endpoint? What are multi-stage builds?",
        "What is the difference between a Docker volume and a bind mount? When should you use each?"
    ],
    "Kubernetes": [
        "Explain the control plane components of Kubernetes (API Server, Controller Manager, Scheduler, etcd) and how they manage state.",
        "What is the difference between a Pod, a Deployment, and a Service in Kubernetes? How does a Service load balance traffic?",
        "How do readiness and liveness probes work in Kubernetes? What happens if a liveness probe fails?"
    ],
    "Git": [
        "Explain the difference between git merge and git rebase. When would you prefer rebasing over merging?",
        "What is git cherry-pick, and how does it work? In what scenarios would you use it?",
        "Describe a standard Git Gitflow branching strategy. How does it differ from GitHub flow?"
    ]
}

def generate_personalized_questions(matched_skills: List[str], num_questions: int = 5) -> List[str]:
    """
    Selects and returns a list of tailored technical interview questions based on the candidate's matched skills.
    
    If the candidate matches few skills, general programming and ML architecture questions are added.
    """
    selected_questions = []
    
    if not matched_skills:
        # Fallback general ML Engineering & Core Coding questions if no skills matched
        return [
            "Explain the bias-variance tradeoff and how you diagnose high bias vs. high variance in an ML model.",
            "Explain the steps you would take to debug an ML model that has high training accuracy but poor test accuracy.",
            "Describe how you would clean, impute, and encode a tabular dataset containing missing values and categorical data.",
            "How do you write unit tests for code that performs data transformations or ML model training?",
            "What strategies would you use to deploy an ML model to support low-latency real-time inference (e.g., < 100ms)?"
        ][:num_questions]
        
    # Standardize matched skill casing
    normalized_matched = [s.lower() for s in matched_skills]
    
    # Identify which skills in the database are matched
    matched_keys = []
    for skill_key in QUESTION_BANK.keys():
        if skill_key.lower() in normalized_matched:
            matched_keys.append(skill_key)
            
    # Round-robin selection across matched skills to ensure diversity
    idx = 0
    q_pool = {key: list(QUESTION_BANK[key]) for key in matched_keys}
    
    while len(selected_questions) < num_questions and q_pool:
        # Get active skill keys
        active_keys = list(q_pool.keys())
        if not active_keys:
            break
            
        for key in active_keys:
            if len(selected_questions) >= num_questions:
                break
            # Pick a question, remove it from the pool
            if q_pool[key]:
                q = q_pool[key].pop(0)
                selected_questions.append(q)
            else:
                # Remove empty skill pools
                del q_pool[key]
                
    # If we still need more questions, fill in from general questions
    if len(selected_questions) < num_questions:
        general_qs = [
            "Explain the difference between overfitting and underfitting. How do you address each?",
            "How would you implement a CI/CD pipeline for updating ML models running in production?",
            "Explain the difference between a validation set and a test set. Why is data leakage a critical concern?",
            "How do you measure similarity or distance in high-dimensional vector spaces?"
        ]
        for gq in general_qs:
            if len(selected_questions) >= num_questions:
                break
            if gq not in selected_questions:
                selected_questions.append(gq)
                
    return selected_questions
