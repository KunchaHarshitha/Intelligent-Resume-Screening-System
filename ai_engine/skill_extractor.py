SKILLS = {
    "python": ["python"], "java": ["java"], "javascript": ["javascript", "js"],
    "typescript": ["typescript"], "react": ["react", "react.js"], "fastapi": ["fastapi"],
    "sql": ["sql", "postgresql", "mysql"], "postgresql": ["postgresql"],
    "machine learning": ["machine learning", "scikit-learn", "sklearn"],
    "nlp": ["nlp", "natural language processing"], "pytorch": ["pytorch"],
    "tensorflow": ["tensorflow"], "docker": ["docker"], "aws": ["aws", "amazon web services"],
    "git": ["git", "github"], "rest api": ["rest api", "restful"],
    "pandas": ["pandas"], "excel": ["excel"], "communication": ["communication"],
    "project management": ["project management", "agile", "scrum"],
}

def extract_skills(text: str, vocabulary=None) -> list[str]:
    import re
    source = (vocabulary or list(SKILLS)).copy()
    haystack = f" {text.lower()} "
    found = []
    for skill in source:
        aliases = SKILLS.get(skill.lower(), [skill.lower()])
        if any(re.search(r"(?<![\w])" + re.escape(a) + r"(?![\w])", haystack) for a in aliases):
            found.append(skill)
    return sorted(set(found), key=str.lower)
