import json
from typing import Optional, Dict, Any
import httpx
from sqlalchemy.orm import Session
from app.models.recommendation import PredictionRecommendation
from app.models.model_patient import ModelPrediction
from app.core.config import get_settings
from fastapi import HTTPException


class RecommendationsService:
    """Service for generating AI lifestyle recommendations for predictions."""

    OPENAI_MODEL = "gpt-4o-mini"  # Lightweight model for supportive guidance
    OPENAI_TIMEOUT = 30  # seconds

    @staticmethod
    def get_recommendations(db: Session, prediction_id: int, current_user: dict) -> Optional[Dict[str, Any]]:
        """Retrieve existing recommendations if they exist."""
        # Verify user owns the prediction
        prediction = db.query(ModelPrediction).filter(
            ModelPrediction.id == prediction_id,
            ModelPrediction.owner_user_id == current_user["user_id"],
        ).first()
        if not prediction:
            raise HTTPException(status_code=404, detail="Prediction not found")

        rec = db.query(PredictionRecommendation).filter(
            PredictionRecommendation.prediction_id == prediction_id
        ).first()

        return rec.content_json if rec else None

    @staticmethod
    def generate_recommendations(db: Session, prediction_id: int, current_user: dict) -> Dict[str, Any]:
        """Generate new recommendations using OpenAI API and store them."""
        # Verify user owns the prediction
        prediction = db.query(ModelPrediction).filter(
            ModelPrediction.id == prediction_id,
            ModelPrediction.owner_user_id == current_user["user_id"],
        ).first()
        if not prediction:
            raise HTTPException(status_code=404, detail="Prediction not found")

        # Check if recommendations already exist (don't regenerate)
        existing = db.query(PredictionRecommendation).filter(
            PredictionRecommendation.prediction_id == prediction_id
        ).first()
        if existing:
            return existing.content_json

        # Extract prediction details
        cancer_type = prediction.cancer_type
        results = prediction.results or {}
        requested_drugs = prediction.requested_drugs or []
        therapy_name = requested_drugs[0] if requested_drugs else "Unknown"
        response_probability = RecommendationsService._extract_response_probability(results)

        # Generate recommendations via OpenAI
        try:
            recommendations = RecommendationsService._call_openai(
                cancer_type=cancer_type,
                therapy=therapy_name,
                response_probability=response_probability,
            )
        except Exception:
            recommendations = RecommendationsService._fallback_recommendations(
                cancer_type=cancer_type,
                therapy=therapy_name,
            )

        # Store recommendations
        rec = PredictionRecommendation(
            prediction_id=prediction_id,
            content_json=recommendations,
        )
        db.add(rec)
        db.commit()
        db.refresh(rec)

        return rec.content_json

    @staticmethod
    def _extract_response_probability(results: dict[str, Any]) -> float:
        """Derive best response probability from per-drug model results map."""
        if not isinstance(results, dict) or not results:
            return 0.5
        probs: list[float] = []
        for item in results.values():
            try:
                probs.append(float((item or {}).get("response_probability", 0.0)))
            except Exception:
                continue
        if not probs:
            return 0.5
        return max(probs)

    @staticmethod
    def _fallback_recommendations(cancer_type: str, therapy: str) -> Dict[str, Any]:
        """Deterministic local fallback when external recommendation provider is unavailable."""
        return {
            "nutrition": [
                f"Maintain balanced meals during {therapy} with adequate protein and hydration.",
                "Prefer small frequent meals if appetite is reduced.",
                "Avoid drastic diet changes without discussing with your care team.",
            ],
            "lifestyle": [
                "Keep regular light activity (for example daily walking) as tolerated.",
                "Prioritize sleep hygiene and stress-reduction routines.",
                "Track fatigue and symptoms in a daily note.",
            ],
            "monitoring": [
                f"Report new or worsening symptoms promptly for {cancer_type} follow-up.",
                "Monitor weight, hydration, and temperature regularly.",
                "Bring your symptom log to clinician visits.",
            ],
            "disclaimer": "Supportive guidance fallback was used because AI service was unavailable. This is not medical advice; consult your clinician.",
        }

    @staticmethod
    def _call_openai(
        cancer_type: str,
        therapy: str,
        response_probability: float,
    ) -> Dict[str, Any]:
        """Call OpenAI API with strict constraints for supportive guidance only."""
        settings = get_settings()
        openai_api_key = settings.OPENAI_API_KEY
        
        # Validate API key is configured and has valid format
        if not openai_api_key or not isinstance(openai_api_key, str) or len(openai_api_key) < 10:
            raise HTTPException(
                status_code=502,
                detail="OpenAI API key not configured. Please set OPENAI_API_KEY in environment variables.",
            )
        
        if not openai_api_key.startswith("sk-"):
            raise HTTPException(
                status_code=502,
                detail="Invalid OpenAI API key format. Key must start with 'sk-'.",
            )

        system_prompt = (
            "You are a medical support assistant generating GENERAL lifestyle guidance. "
            "You MUST NOT give medical or medication advice. "
            "You must output STRICT JSON and nothing else."
        )

        user_prompt = (
            f"Cancer type: {cancer_type}\n"
            f"Therapy: {therapy}\n"
            f"Predicted response probability: {response_probability:.2f}\n\n"
            "Return JSON with keys: nutrition, lifestyle, monitoring, disclaimer.\n"
            "Each of nutrition/lifestyle/monitoring must be an array of 3-5 short bullet strings.\n"
            "Disclaimer must say it is not medical advice and to consult clinician."
        )

        try:
            with httpx.Client(timeout=RecommendationsService.OPENAI_TIMEOUT) as client:
                response = client.post(
                    "https://api.openai.com/v1/chat/completions",
                    json={
                        "model": RecommendationsService.OPENAI_MODEL,
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt},
                        ],
                        "temperature": 0.7,
                        "max_tokens": 800,
                    },
                    headers={
                        "Authorization": f"Bearer {openai_api_key}",
                        "Content-Type": "application/json",
                    },
                )
                response.raise_for_status()
        except httpx.TimeoutException:
            raise HTTPException(
                status_code=502,
                detail="Recommendation generation timed out. Please try again.",
            )
        except httpx.HTTPError as e:
            raise HTTPException(
                status_code=502,
                detail=f"Failed to generate recommendations: {str(e)}",
            )

        try:
            data = response.json()
            content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
            recommendations = RecommendationsService._parse_recommendations_content(content)

            # Normalize structure for resilient MVP behavior.
            normalized: Dict[str, Any] = {
                "nutrition": recommendations.get("nutrition", []),
                "lifestyle": recommendations.get("lifestyle", []),
                "monitoring": recommendations.get("monitoring", []),
                "disclaimer": recommendations.get(
                    "disclaimer",
                    "Supportive guidance only; this is not medical advice. Consult your clinician.",
                ),
            }
            for key in ["nutrition", "lifestyle", "monitoring"]:
                if not isinstance(normalized[key], list):
                    normalized[key] = [str(normalized[key])]
            if not isinstance(normalized["disclaimer"], str):
                normalized["disclaimer"] = str(normalized["disclaimer"])
            return normalized
        except json.JSONDecodeError:
            raise HTTPException(
                status_code=502,
                detail="Invalid response format from recommendation service",
            )
        except Exception as e:
            raise HTTPException(
                status_code=502,
                detail=f"Error processing recommendations: {str(e)}",
            )

    @staticmethod
    def _parse_recommendations_content(content: str) -> Dict[str, Any]:
        """Parse model output that may be plain JSON or markdown-wrapped JSON."""
        text = (content or "").strip()
        if not text:
            raise ValueError("Empty model response")

        # Common case: strict JSON
        try:
            parsed = json.loads(text)
            if isinstance(parsed, dict):
                return parsed
        except Exception:
            pass

        # Fallback: markdown code fence ```json ... ```
        if "```" in text:
            parts = text.split("```")
            for block in parts:
                candidate = block.strip()
                if candidate.startswith("json"):
                    candidate = candidate[4:].strip()
                if not candidate:
                    continue
                try:
                    parsed = json.loads(candidate)
                    if isinstance(parsed, dict):
                        return parsed
                except Exception:
                    continue

        # Fallback: first JSON object substring
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            candidate = text[start:end + 1]
            parsed = json.loads(candidate)
            if isinstance(parsed, dict):
                return parsed

        raise json.JSONDecodeError("Unable to parse JSON object", text, 0)
