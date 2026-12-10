from datetime import datetime
from typing import Any

from pydantic import BaseModel, EmailStr, Field, field_validator


class UserCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=160)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    field_of_study: str | None = None
    institution: str | None = None
    learning_focus: str | None = None

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Full name must contain at least 2 non-space characters.")
        return cleaned


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1)


class UserProfile(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    field_of_study: str | None = None
    institution: str | None = None
    learning_focus: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ProfileUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=160)
    field_of_study: str | None = Field(default=None, max_length=160)
    institution: str | None = Field(default=None, max_length=180)
    learning_focus: str | None = Field(default=None, max_length=220)

    @field_validator("full_name")
    @classmethod
    def validate_optional_full_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Full name must contain at least 2 non-space characters.")
        return cleaned


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserProfile


class ReactionRead(BaseModel):
    id: int
    reaction_id: str | None = None
    reaction_name: str
    difficulty: str | None = None
    prediction_source: str | None = None
    original_filename: str | None = None
    image_path: str | None = None
    equation: str | None = None
    reaction_type: str | None = None
    summary: str | None = None
    mechanism: str | None = None
    reactants: list[Any] | None = None
    products: list[Any] | None = None
    conditions: list[Any] | None = None
    catalyst: str | None = None
    temperature: str | None = None
    safety_notes: str | None = None
    extracted_text: str | None = None
    ocr_confidence: float | None = None
    requires_verification: bool
    visualization_data: dict[str, Any] | None = None
    created_at: datetime
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}


class ReactionAnalyzeRequest(BaseModel):
    reaction_id: str | None = Field(default=None, max_length=120)
    equation: str | None = Field(default=None, max_length=600)
    smiles: str | None = Field(default=None, max_length=600)
    save_history: bool = True


class ReactionReanalyzeRequest(BaseModel):
    equation: str = Field(min_length=1, max_length=600)


class ReactionValidateRequest(BaseModel):
    equation: str | None = Field(default=None, max_length=600)
    reactant_smiles: list[str] | None = None
    product_smiles: list[str] | None = None
    reactant_coefficients: list[int] | None = None
    product_coefficients: list[int] | None = None


class ReactionVisualizeRequest(BaseModel):
    reaction_id: str | None = Field(default=None, max_length=120)
    smiles: str | None = Field(default=None, max_length=600)
    equation: str | None = Field(default=None, max_length=600)


class ReactionExamplesFilter(BaseModel):
    difficulty: str | None = Field(default=None, pattern="^(easy|medium|hard)$")


class HybridReactionResponse(BaseModel):
    success: bool
    id: int | None = None
    reaction_id: str | None = None
    reaction_name: str
    difficulty: str | None = None
    prediction_source: str
    equation: str | None = None
    reactants: list[Any] = []
    products: list[Any] = []
    reagents: list[Any] = []
    catalyst: str | None = None
    temperature: str | None = None
    pressure: str | None = None
    conditions: dict[str, Any] = {}
    reaction_type: str | None = None
    summary: str | None = None
    mechanism: str | None = None
    safety_notes: str | None = None
    molecular_data: dict[str, Any] = {}
    bond_changes: dict[str, Any] = {}
    mechanism_steps: list[Any] = []
    explanations: dict[str, Any] = {}
    scientific_references: list[str] = []
    validation_status: str = "VALIDATED_CURATED"
    extracted_text: str | None = None
    ocr_confidence: float | None = None
    requires_verification: bool = False
    ml_auxiliary: dict[str, Any] = {}
    visualization_data: dict[str, Any] = {}
    visualization_available: bool = False
    explanation: str = ""


class MoleculeValidateRequest(BaseModel):
    query: str = Field(min_length=1, max_length=600)
    name: str | None = Field(default=None, max_length=220)


class MoleculeSaveRequest(BaseModel):
    name: str = Field(min_length=1, max_length=220)
    smiles: str = Field(min_length=1, max_length=600)
    source: str | None = Field(default="manual", max_length=80)
    identifiers: dict[str, Any] | None = None


class MoleculeRead(BaseModel):
    id: int | None = None
    name: str
    smiles: str
    formula: str | None = None
    molecular_weight: float | None = None
    source: str | None = None
    identifiers: dict[str, Any] | None = None
    properties: dict[str, Any] | None = None
    visualization_data: dict[str, Any] | None = None
    created_at: datetime | None = None

    model_config = {"from_attributes": True}


class ChemicalSearchResult(BaseModel):
    name: str
    smiles: str
    formula: str | None = None
    molecular_weight: float | None = None
    source: str
    identifiers: dict[str, Any] | None = None


class FlashcardProgress(BaseModel):
    state: str = "new"
    attempts: int = 0
    correct_recalls: int = 0
    review_count: int = 0
    last_reviewed_at: datetime | None = None
    next_review_at: datetime | None = None

    model_config = {"from_attributes": True}


class FlashcardRead(BaseModel):
    id: int
    topic: str
    difficulty: str
    front: str
    back: str
    example: str | None = None
    progress: FlashcardProgress


class FlashcardReviewRequest(BaseModel):
    state: str = Field(pattern="^(known|learning|needs_revision)$")
    correct: bool = False


class QuizChoiceRead(BaseModel):
    id: int
    text: str

    model_config = {"from_attributes": True}


class QuizQuestionRead(BaseModel):
    id: int
    topic: str
    difficulty: str
    prompt: str
    choices: list[QuizChoiceRead]

    model_config = {"from_attributes": True}


class QuizAnswerRequest(BaseModel):
    question_id: int
    choice_id: int | None = None


class QuizSubmitRequest(BaseModel):
    topic: str | None = Field(default=None, max_length=120)
    difficulty: str | None = Field(default=None, max_length=40)
    answers: list[QuizAnswerRequest]


class QuizResponseRead(BaseModel):
    question_id: int
    prompt: str
    selected_choice_id: int | None
    correct_choice_id: int
    is_correct: bool
    explanation: str


class QuizAttemptRead(BaseModel):
    id: int
    topic: str | None = None
    difficulty: str | None = None
    total_questions: int
    answered_questions: int
    score: int
    percentage: float
    created_at: datetime
    responses: list[QuizResponseRead] = []

    model_config = {"from_attributes": True}


class ProfileProgress(BaseModel):
    total_quizzes_attempted: int
    average_quiz_score: float | None = None
    recent_quiz_scores: list[dict[str, Any]]
    topic_accuracy: list[dict[str, Any]]
    flashcards_reviewed: int
    flashcards_known: int
    flashcards_needing_revision: int
    saved_molecules: int
    saved_reactions: int
    learning_streak_days: int = 0
    recent_activity: list[dict[str, Any]]
