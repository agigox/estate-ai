"""Local experimental API. Run with uvicorn api.main:app on loopback only."""

from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from src.inference import load_bundle, simulate
# Import the document assistant functions and supported filenames.
from src.rag import PROPERTY_NAMES, load_documents, create_chunks, ask_documents


class PredictionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    commune_code: str = Field(pattern=r"^78\d{3}$")
    property_type: Literal["apartment", "house"]
    built_area_m2: float = Field(gt=0, allow_inf_nan=False)
    main_rooms: int = Field(gt=0)
    # Require explicit acknowledgement of supported area and transaction meanings.
    area_basis: Literal["dvf_built"]
    transaction_scope: Literal["single_dwelling_full_ownership"]


class ScenarioResult(BaseModel):
    dependency_recorded: bool
    label: str
    estimated_transaction_price_eur: float = Field(gt=0, allow_inf_nan=False)


class PredictionResponse(BaseModel):
    status: Literal["experimental"]
    currency: Literal["EUR"]
    model_version: str
    data_version: str
    scenarios: list[ScenarioResult] = Field(min_length=2, max_length=2)
    notices: list[str]


def create_app(bundle_dir=None):
    directory = bundle_dir or Path(__file__).resolve().parents[1] / "models/dvf-demo-v1"

    @asynccontextmanager
    async def lifespan(app):
        try:
            app.state.bundle = load_bundle(directory)
        except Exception:
            # A missing/corrupt artifact must not lead to a fabricated estimate.
            app.state.bundle = None
        yield
        app.state.bundle = None

    app = FastAPI(title="Yvelines experimental simulations", lifespan=lifespan)

    @app.exception_handler(RequestValidationError)
    async def invalid_request(request, exc):
        # Do not echo raw values (including non-finite numbers) or internal traces.
        return JSONResponse(status_code=422, content={"detail": {"code": "invalid_input"}})

    @app.get("/health")
    def health():
        if getattr(app.state, "bundle", None) is None:
            raise HTTPException(503, detail={"code": "model_unavailable"})
        return {"status": "ready", "experimental": True}

    @app.post("/predict", response_model=PredictionResponse)
    def predict(request: PredictionRequest):
        bundle = getattr(app.state, "bundle", None)
        if bundle is None:
            raise HTTPException(503, detail={"code": "model_unavailable"})
        try:
            return simulate(*bundle, request)
        except ValueError as exc:
            reasons = {"unsupported_commune_type", "unsupported_dependency_scenarios",
                       "area_outside_training_support", "rooms_outside_training_support"}
            if str(exc) in reasons:
                raise HTTPException(422, detail={"code": str(exc)}) from None
            raise HTTPException(503, detail={"code": "prediction_unavailable"}) from None
        except Exception:
            raise HTTPException(503, detail={"code": "prediction_unavailable"}) from None
    # Answer a question using the explicitly selected property document.
    @app.post("/documents/ask", response_model=DocumentQuestionResponse)
    def ask_document(request: DocumentQuestionRequest):
        # Reject unknown filenames before reading documents or calling Ollama.
        if request.filename not in PROPERTY_NAMES:
            raise HTTPException(
                status_code=422,
                detail={"code": "unknown_document"},
            )

        try:
            # Load the PDFs and split their pages into passages.
            chunks = create_chunks(load_documents())

            # Refuse to answer if the selected document has no usable text.
            if not any(
                chunk["filename"] == request.filename for chunk in chunks
            ):
                raise HTTPException(
                    status_code=503,
                    detail={"code": "document_unavailable"},
                )

            # Generate the answer and return the retrieved passages.
            result = ask_documents(
                request.question,
                request.filename,
                chunks,
            )
            # Validate inside the error boundary so malformed results return 503.
            return DocumentQuestionResponse.model_validate(result)

        # Preserve the explicit HTTP error raised above.
        except HTTPException:
            raise

        # Hide internal errors when PDFs or Ollama are unavailable.
        except Exception:
            raise HTTPException(
                status_code=503,
                detail={"code": "document_assistant_unavailable"},
            ) from None

    return app

# Define the data accepted by the document assistant.
class DocumentQuestionRequest(BaseModel):
    # Reject extra fields and incorrect value types.
    model_config = ConfigDict(extra="forbid", strict=True)

    # Require a question containing at least one non-whitespace character.
    question: str = Field(min_length=1, max_length=1000, pattern=r"\S")

    # Accept a filename; the retrieval function validates the catalog.
    filename: str = Field(min_length=1, max_length=200)


# Describe one passage supplied to the language model.
class RetrievedPassage(BaseModel):
    # Identify the source PDF.
    filename: str

    # Use page numbers starting from 1.
    page: int = Field(ge=1)

    # Include the original passage text.
    text: str


# Define the response returned by the document assistant.
class DocumentQuestionResponse(BaseModel):
    # Include the generated answer or missing-information message.
    answer: str

    # Include the retrieved evidence, not automatically verified citations.
    retrieved_passages: list[RetrievedPassage] = Field(max_length=3)

app = create_app()
