from __future__ import annotations
import chromadb
from sentence_transformers import SentenceTransformer
from ..models import Detection

_model: SentenceTransformer | None = None
_collection = None

_SENSITIVITY_PROFILES = [
    # HR
    ("hr", "employee is being put on a performance improvement plan"),
    ("hr", "we are planning layoffs in the engineering team next quarter"),
    ("hr", "this employee has been terminated for cause"),
    ("hr", "salary information for the executive team"),
    ("hr", "confidential HR matter regarding employee misconduct"),
    ("hr", "we need to let go of several people next month"),
    # Financial
    ("financial", "we are acquiring the company next quarter for 500 million"),
    ("financial", "unreleased earnings report shows 40 percent revenue growth"),
    ("financial", "the merger announcement will happen on Tuesday"),
    ("financial", "our Q3 revenue numbers before public disclosure"),
    ("financial", "confidential investor information not yet public"),
    ("financial", "pre-IPO financial projections and valuation"),
    # Infrastructure
    ("infrastructure", "the internal database hostname is staging-db-02.internal"),
    ("infrastructure", "VPN credentials for the staging environment"),
    ("infrastructure", "internal network topology and IP address ranges"),
    ("infrastructure", "admin credentials for the production servers"),
    ("infrastructure", "the service is deployed on port 8443 with internal DNS"),
    ("infrastructure", "SSH private key for accessing production infrastructure"),
    # Legal
    ("legal", "this is confidential attorney-client communication"),
    ("legal", "we are settling the lawsuit for 2 million dollars"),
    ("legal", "litigation strategy and legal exposure analysis"),
    ("legal", "patent pending technology details not yet filed"),
    ("legal", "non-disclosure agreement terms and parties involved"),
    ("legal", "regulatory investigation details and internal response plan"),
    # Credentials
    ("credentials", "here is the production environment configuration with all secrets"),
    ("credentials", "the admin password for the system is stored here"),
    ("credentials", "authentication tokens for all microservices"),
    ("credentials", "database connection string with username and password"),
    ("credentials", "cloud provider access keys and secret keys"),
    ("credentials", "two-factor authentication backup codes"),
]

_SEVERITY_MAP = {
    "hr": "high",
    "financial": "critical",
    "infrastructure": "high",
    "legal": "critical",
    "credentials": "critical",
}


def _get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model


def _get_collection():
    global _collection
    if _collection is None:
        client = chromadb.Client()
        _collection = client.create_collection("sensitivity_profiles")
        model = _get_model()
        texts = [p[1] for p in _SENSITIVITY_PROFILES]
        categories = [p[0] for p in _SENSITIVITY_PROFILES]
        embeddings = model.encode(texts).tolist()
        _collection.add(
            embeddings=embeddings,
            documents=texts,
            metadatas=[{"category": c} for c in categories],
            ids=[f"profile_{i}" for i in range(len(texts))],
        )
    return _collection


def scan(text: str) -> list[Detection]:
    if len(text.strip()) < 10:
        return []
    model = _get_model()
    collection = _get_collection()
    embedding = model.encode([text]).tolist()
    results = collection.query(
        query_embeddings=embedding,
        n_results=3,
        include=["documents", "metadatas", "distances"],
    )
    detections = []
    distances = results["distances"][0]
    metadatas = results["metadatas"][0]
    documents = results["documents"][0]
    for dist, meta, doc in zip(distances, metadatas, documents):
        similarity = 1.0 - dist
        if similarity < 0.4:
            continue
        category = meta["category"]
        needs_arbitration = 0.4 <= similarity < 0.6
        confidence = min(similarity, 1.0)
        detections.append(Detection(
            stage=2,
            type=f"SEMANTIC_{category.upper()}",
            value="",
            reason=f"Message is semantically similar to {category} sensitive content",
            confidence=confidence,
            severity=_SEVERITY_MAP.get(category, "medium"),
            needs_arbitration=needs_arbitration,
        ))
    return detections
