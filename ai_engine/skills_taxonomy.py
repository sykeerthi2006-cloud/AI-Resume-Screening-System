"""
Structured skills taxonomy and semantic synonym/concept graph for the AI Resume Screening System.

This module intentionally avoids paid external APIs and runs deterministically on any machine.
It maps canonical technical and soft skills to categories, aliases, and semantically related
terms/concepts so the matching engine can recognize contextual matches (e.g., "Machine Learning"
<-> "predictive modeling", "classification", "regression", "model training").
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Set, Tuple


@dataclass(frozen=True)
class SkillEntry:
    canonical: str
    category: str  # programming_language | framework | library | database | cloud | ml_ai | dev_tool | soft_skill | methodology
    aliases: Tuple[str, ...] = ()
    related_concepts: Tuple[str, ...] = ()


# Comprehensive canonical skill taxonomy
SKILLS_TAXONOMY: Tuple[SkillEntry, ...] = (
    # Programming Languages
    SkillEntry("Python", "programming_language", ("python3", "py"), ("django", "flask", "fastapi", "pandas", "numpy")),
    SkillEntry("JavaScript", "programming_language", ("js", "ecmascript", "es6"), ("typescript", "node.js", "react", "frontend")),
    SkillEntry("TypeScript", "programming_language", ("ts",), ("javascript", "react", "angular", "next.js")),
    SkillEntry("Java", "programming_language", ("core java", "j2ee", "jdk"), ("spring boot", "hibernate", "maven", "gradle")),
    SkillEntry("C++", "programming_language", ("cpp", "c/c++"), ("stl", "memory management", "systems programming")),
    SkillEntry("C#", "programming_language", ("csharp", "c-sharp", ".net c#"), (".net", "asp.net", "unity")),
    SkillEntry("C", "programming_language", ("ansi c", "embedded c"), ("pointers", "systems programming", "linux")),
    SkillEntry("Go", "programming_language", ("golang",), ("goroutines", "microservices", "concurrency")),
    SkillEntry("Rust", "programming_language", ("rustlang",), ("systems programming", "memory safety", "cargo")),
    SkillEntry("SQL", "programming_language", ("structured query language", "t-sql", "pl/sql"), ("postgresql", "mysql", "database", "queries")),
    SkillEntry("R", "programming_language", ("r language", "r programming"), ("statistics", "ggplot2", "data analysis")),
    SkillEntry("Kotlin", "programming_language", (), ("android", "jvm", "spring boot")),
    SkillEntry("Swift", "programming_language", ("swiftui",), ("ios", "xcode", "mobile development")),
    SkillEntry("PHP", "programming_language", ("php7", "php8"), ("laravel", "wordpress", "symfony")),
    SkillEntry("Ruby", "programming_language", ("ruby on rails",), ("rails", "backend")),
    SkillEntry("Scala", "programming_language", (), ("spark", "jvm", "big data")),
    SkillEntry("HTML", "programming_language", ("html5",), ("css", "web development", "frontend")),
    SkillEntry("CSS", "programming_language", ("css3", "scss", "sass"), ("html", "tailwind css", "responsive design")),
    SkillEntry("Bash", "programming_language", ("shell scripting", "sh", "powershell"), ("linux", "automation", "cli")),
    SkillEntry("MATLAB", "programming_language", (), ("signal processing", "numerical computing", "simulation")),

    # Frameworks
    SkillEntry("React", "framework", ("react.js", "reactjs"), ("frontend", "redux", "next.js", "hooks", "spa")),
    SkillEntry("Next.js", "framework", ("nextjs", "next js"), ("react", "ssr", "vercel", "frontend")),
    SkillEntry("Angular", "framework", ("angularjs", "angular.js"), ("typescript", "rxjs", "frontend")),
    SkillEntry("Vue.js", "framework", ("vue", "vuejs"), ("nuxt", "frontend", "pinia")),
    SkillEntry("Node.js", "framework", ("nodejs", "node js"), ("express.js", "javascript", "backend", "api")),
    SkillEntry("Express.js", "framework", ("express", "expressjs"), ("node.js", "rest api", "middleware")),
    SkillEntry("FastAPI", "framework", ("fast api",), ("python", "pydantic", "rest api", "uvicorn")),
    SkillEntry("Django", "framework", ("django rest framework", "drf"), ("python", "orm", "web framework")),
    SkillEntry("Flask", "framework", (), ("python", "rest api", "microservices")),
    SkillEntry("Spring Boot", "framework", ("spring", "spring framework", "spring mvc"), ("java", "microservices", "hibernate")),
    SkillEntry("ASP.NET", "framework", (".net", ".net core", "dotnet"), ("c#", "web api", "entity framework")),
    SkillEntry("Tailwind CSS", "framework", ("tailwind", "tailwindcss"), ("css", "responsive design", "ui")),
    SkillEntry("Bootstrap", "framework", (), ("css", "responsive design", "ui")),
    SkillEntry("Flutter", "framework", (), ("dart", "mobile development", "cross-platform")),
    SkillEntry("React Native", "framework", (), ("react", "mobile development", "ios", "android")),
    SkillEntry("GraphQL", "framework", ("apollo graphql",), ("api", "rest api", "schema")),
    SkillEntry("Ruby on Rails", "framework", ("rails", "ror"), ("ruby", "mvc")),
    SkillEntry("Laravel", "framework", (), ("php", "mvc", "eloquent")),
    SkillEntry("NestJS", "framework", ("nest.js",), ("node.js", "typescript", "backend")),

    # Libraries
    SkillEntry("Pandas", "library", (), ("data analysis", "dataframes", "data wrangling", "python")),
    SkillEntry("NumPy", "library", (), ("numerical computing", "arrays", "linear algebra", "python")),
    SkillEntry("Scikit-learn", "library", ("sklearn", "scikit learn"), ("machine learning", "classification", "regression", "clustering")),
    SkillEntry("TensorFlow", "library", ("tf", "tensorflow 2"), ("deep learning", "neural networks", "keras")),
    SkillEntry("PyTorch", "library", ("torch",), ("deep learning", "neural networks", "transformers")),
    SkillEntry("Keras", "library", (), ("deep learning", "tensorflow", "neural networks")),
    SkillEntry("spaCy", "library", (), ("nlp", "named entity recognition", "tokenization")),
    SkillEntry("NLTK", "library", (), ("nlp", "text processing", "tokenization")),
    SkillEntry("Hugging Face", "library", ("huggingface", "transformers"), ("nlp", "llm", "bert", "fine-tuning")),
    SkillEntry("OpenCV", "library", ("cv2",), ("computer vision", "image processing")),
    SkillEntry("Matplotlib", "library", (), ("data visualization", "plotting")),
    SkillEntry("Seaborn", "library", (), ("data visualization", "statistics")),
    SkillEntry("Plotly", "library", (), ("data visualization", "interactive charts", "dashboard")),
    SkillEntry("SQLAlchemy", "library", (), ("orm", "python", "database", "postgresql")),
    SkillEntry("Redux", "library", ("redux toolkit",), ("react", "state management")),
    SkillEntry("LangChain", "library", ("langgraph",), ("llm", "rag", "generative ai", "ai agents")),
    SkillEntry("XGBoost", "library", (), ("gradient boosting", "machine learning", "tabular data")),
    SkillEntry("LightGBM", "library", (), ("gradient boosting", "machine learning")),
    SkillEntry("PySpark", "library", ("apache spark", "spark"), ("big data", "distributed computing", "etl")),
    SkillEntry("BeautifulSoup", "library", ("bs4",), ("web scraping", "html parsing")),
    SkillEntry("Selenium", "library", (), ("test automation", "web scraping", "qa")),
    SkillEntry("Playwright", "library", (), ("test automation", "e2e testing", "qa")),
    SkillEntry("Pydantic", "library", (), ("fastapi", "data validation", "python")),

    # Databases
    SkillEntry("PostgreSQL", "database", ("postgres", "psql"), ("sql", "relational database", "rds")),
    SkillEntry("MySQL", "database", ("mariadb",), ("sql", "relational database")),
    SkillEntry("SQLite", "database", (), ("sql", "relational database", "embedded database")),
    SkillEntry("MongoDB", "database", ("mongo",), ("nosql", "document database")),
    SkillEntry("Redis", "database", (), ("caching", "in-memory database", "key-value")),
    SkillEntry("Elasticsearch", "database", ("elastic search", "elk"), ("search engine", "logging", "full-text search")),
    SkillEntry("Cassandra", "database", ("apache cassandra",), ("nosql", "distributed database")),
    SkillEntry("DynamoDB", "database", ("aws dynamodb",), ("nosql", "aws", "serverless")),
    SkillEntry("Oracle", "database", ("oracle db",), ("sql", "enterprise database")),
    SkillEntry("SQL Server", "database", ("mssql", "microsoft sql server"), ("sql", "t-sql")),
    SkillEntry("Neo4j", "database", (), ("graph database", "cypher")),
    SkillEntry("Pinecone", "database", (), ("vector database", "embeddings", "rag")),
    SkillEntry("Firebase", "database", ("firestore",), ("nosql", "baas", "realtime")),
    SkillEntry("Snowflake", "database", (), ("data warehouse", "sql", "analytics")),
    SkillEntry("BigQuery", "database", ("google bigquery",), ("data warehouse", "gcp", "sql")),

    # Cloud & DevOps
    SkillEntry("AWS", "cloud", ("amazon web services", "ec2", "s3", "lambda", "sagemaker"), ("cloud computing", "devops", "iam")),
    SkillEntry("Azure", "cloud", ("microsoft azure", "azure devops"), ("cloud computing", "aks")),
    SkillEntry("GCP", "cloud", ("google cloud", "google cloud platform"), ("cloud computing", "bigquery", "gke")),
    SkillEntry("Docker", "cloud", ("containerization", "dockerfile", "docker compose"), ("kubernetes", "devops", "ci/cd")),
    SkillEntry("Kubernetes", "cloud", ("k8s", "helm"), ("docker", "container orchestration", "devops")),
    SkillEntry("Terraform", "cloud", ("iac", "infrastructure as code"), ("aws", "devops", "cloud")),
    SkillEntry("CI/CD", "cloud", ("continuous integration", "continuous deployment", "continuous delivery"), ("github actions", "jenkins", "gitlab ci")),
    SkillEntry("GitHub Actions", "cloud", (), ("ci/cd", "automation", "git")),
    SkillEntry("Jenkins", "cloud", (), ("ci/cd", "devops", "build automation")),
    SkillEntry("GitLab CI", "cloud", ("gitlab ci/cd",), ("ci/cd", "devops")),
    SkillEntry("Ansible", "cloud", (), ("configuration management", "automation", "devops")),
    SkillEntry("Nginx", "cloud", (), ("reverse proxy", "load balancing", "web server")),
    SkillEntry("Kafka", "cloud", ("apache kafka",), ("event streaming", "message queue", "microservices")),
    SkillEntry("RabbitMQ", "cloud", (), ("message queue", "microservices", "async")),
    SkillEntry("Airflow", "cloud", ("apache airflow",), ("data pipeline", "etl", "orchestration")),
    SkillEntry("MLflow", "cloud", (), ("mlops", "experiment tracking", "model registry")),

    # ML / AI / Data Science
    SkillEntry(
        "Machine Learning",
        "ml_ai",
        ("ml", "machine-learning"),
        ("predictive modeling", "classification", "regression", "model training", "feature engineering", "supervised learning", "unsupervised learning", "clustering", "cross-validation", "scikit-learn", "xgboost", "random forest"),
    ),
    SkillEntry(
        "Deep Learning",
        "ml_ai",
        ("dl", "neural networks", "artificial neural networks", "ann"),
        ("cnn", "rnn", "lstm", "transformer", "backpropagation", "pytorch", "tensorflow", "keras", "gpu training"),
    ),
    SkillEntry(
        "Natural Language Processing",
        "ml_ai",
        ("nlp", "text mining", "computational linguistics"),
        ("tokenization", "lemmatization", "named entity recognition", "ner", "sentiment analysis", "tf-idf", "word embeddings", "bert", "spacy", "nltk", "text classification"),
    ),
    SkillEntry(
        "Computer Vision",
        "ml_ai",
        ("cv", "image processing"),
        ("object detection", "image classification", "segmentation", "yolo", "opencv", "cnn"),
    ),
    SkillEntry(
        "Large Language Models",
        "ml_ai",
        ("llm", "llms", "generative ai", "genai"),
        ("rag", "retrieval augmented generation", "prompt engineering", "fine-tuning", "langchain", "openai", "transformers", "vector database"),
    ),
    SkillEntry(
        "Data Science",
        "ml_ai",
        ("data scientist",),
        ("statistics", "hypothesis testing", "exploratory data analysis", "eda", "machine learning", "pandas", "data visualization"),
    ),
    SkillEntry(
        "Data Analysis",
        "ml_ai",
        ("data analytics", "business analytics"),
        ("sql", "excel", "power bi", "tableau", "eda", "reporting", "kpi", "dashboard"),
    ),
    SkillEntry(
        "Data Engineering",
        "ml_ai",
        ("etl", "elt", "data pipeline", "data pipelines"),
        ("spark", "airflow", "snowflake", "bigquery", "data warehouse", "sql"),
    ),
    SkillEntry(
        "Feature Engineering",
        "ml_ai",
        (),
        ("machine learning", "data preprocessing", "normalization", "encoding", "dimensionality reduction"),
    ),
    SkillEntry(
        "MLOps",
        "ml_ai",
        ("ml ops", "model deployment"),
        ("mlflow", "docker", "kubernetes", "model monitoring", "ci/cd"),
    ),
    SkillEntry(
        "Statistics",
        "ml_ai",
        ("statistical analysis", "probability", "statistical modeling"),
        ("hypothesis testing", "a/b testing", "bayesian", "regression", "p-value"),
    ),
    SkillEntry(
        "Power BI",
        "ml_ai",
        ("powerbi",),
        ("data visualization", "dax", "dashboard", "business intelligence"),
    ),
    SkillEntry(
        "Tableau",
        "ml_ai",
        (),
        ("data visualization", "dashboard", "business intelligence"),
    ),

    # Development Tools & Architecture
    SkillEntry("Git", "dev_tool", ("github", "gitlab", "bitbucket", "version control"), ("ci/cd", "branching", "code review")),
    SkillEntry("Linux", "dev_tool", ("unix", "ubuntu", "centos", "debian"), ("bash", "shell scripting", "devops")),
    SkillEntry("REST API", "dev_tool", ("restful api", "rest apis", "restful", "web api", "api development"), ("http", "json", "fastapi", "openapi", "swagger")),
    SkillEntry("Microservices", "dev_tool", ("microservice architecture",), ("docker", "kubernetes", "api gateway", "distributed systems")),
    SkillEntry("System Design", "dev_tool", ("software architecture", "distributed systems"), ("scalability", "load balancing", "caching", "high availability")),
    SkillEntry("Unit Testing", "dev_tool", ("pytest", "jest", "junit", "mocha", "automated testing", "qa testing"), ("tdd", "test coverage", "ci/cd")),
    SkillEntry("Jira", "dev_tool", ("confluence",), ("agile", "scrum", "project management")),
    SkillEntry("Figma", "dev_tool", (), ("ui/ux", "wireframing", "prototyping", "design")),
    SkillEntry("Postman", "dev_tool", ("swagger", "openapi"), ("rest api", "api testing")),
    SkillEntry("Excel", "dev_tool", ("microsoft excel", "ms excel", "pivot tables"), ("data analysis", "vlookup", "spreadsheets")),
    SkillEntry("VS Code", "dev_tool", ("visual studio code",), ("ide", "debugging")),

    # Methodologies
    SkillEntry("Agile", "methodology", ("scrum", "kanban", "sprint planning"), ("jira", "cross-functional", "iterative development")),
    SkillEntry("DevOps", "methodology", ("sre", "site reliability engineering"), ("ci/cd", "docker", "kubernetes", "monitoring")),
    SkillEntry("UI/UX Design", "methodology", ("ui/ux", "user experience", "user interface", "product design"), ("figma", "wireframing", "accessibility")),
    SkillEntry("Cybersecurity", "methodology", ("information security", "infosec", "appsec", "owasp"), ("encryption", "iam", "penetration testing", "vulnerability assessment")),

    # Soft Skills
    SkillEntry("Communication", "soft_skill", ("verbal communication", "written communication", "presentation skills"), ("stakeholder management", "storytelling")),
    SkillEntry("Leadership", "soft_skill", ("team leadership", "mentoring", "people management", "tech lead"), ("delegation", "coaching")),
    SkillEntry("Problem Solving", "soft_skill", ("analytical thinking", "critical thinking", "troubleshooting"), ("debugging", "root cause analysis")),
    SkillEntry("Collaboration", "soft_skill", ("teamwork", "cross-functional collaboration", "team player"), ("agile", "pair programming")),
    SkillEntry("Project Management", "soft_skill", ("program management", "delivery management"), ("roadmap", "risk management", "stakeholder management")),
    SkillEntry("Time Management", "soft_skill", ("prioritization", "organization skills"), ("deadlines", "multitasking")),
    SkillEntry("Adaptability", "soft_skill", ("fast learner", "continuous learning", "flexibility"), ()),
    SkillEntry("Stakeholder Management", "soft_skill", ("client management", "customer focus"), ("communication", "requirements gathering")),
)


def build_lookups() -> Tuple[
    Dict[str, SkillEntry],
    Dict[str, str],
    Dict[str, Set[str]],
]:
    by_canonical: Dict[str, SkillEntry] = {}
    alias_to_canonical: Dict[str, str] = {}
    concept_to_canonicals: Dict[str, Set[str]] = {}

    for entry in SKILLS_TAXONOMY:
        key = entry.canonical.lower()
        by_canonical[key] = entry
        alias_to_canonical[key] = entry.canonical
        for alias in entry.aliases:
            alias_to_canonical[alias.lower()] = entry.canonical
        for concept in entry.related_concepts:
            c_lower = concept.lower()
            concept_to_canonicals.setdefault(c_lower, set()).add(entry.canonical)

    return by_canonical, alias_to_canonical, concept_to_canonicals


SKILLS_BY_KEY, ALIAS_TO_CANONICAL, CONCEPT_TO_CANONICALS = build_lookups()
ALL_TECHNICAL_CATEGORIES = {
    "programming_language",
    "framework",
    "library",
    "database",
    "cloud",
    "ml_ai",
    "dev_tool",
    "methodology",
}

DEGREE_RANK = {
    "phd": 5,
    "doctorate": 5,
    "ph.d": 5,
    "master": 4,
    "m.tech": 4,
    "m.e": 4,
    "m.s": 4,
    "ms": 4,
    "m.sc": 4,
    "msc": 4,
    "mba": 4,
    "mca": 4,
    "bachelor": 3,
    "b.tech": 3,
    "b.e": 3,
    "b.s": 3,
    "bs": 3,
    "b.sc": 3,
    "bsc": 3,
    "bca": 3,
    "b.com": 3,
    "bba": 3,
    "associate": 2,
    "diploma": 2,
    "high school": 1,
    "secondary": 1,
}


def normalize_skill(name: str) -> str:
    cleaned = name.strip().lower()
    if cleaned in ALIAS_TO_CANONICAL:
        return ALIAS_TO_CANONICAL[cleaned]
    return name.strip()


def get_skill_category(name: str) -> str:
    norm = normalize_skill(name).lower()
    entry = SKILLS_BY_KEY.get(norm)
    return entry.category if entry else "other"


def get_related_terms(name: str) -> Set[str]:
    norm = normalize_skill(name).lower()
    entry = SKILLS_BY_KEY.get(norm)
    if not entry:
        return set()
    terms = {a.lower() for a in entry.aliases}
    terms.update(c.lower() for c in entry.related_concepts)
    return terms
