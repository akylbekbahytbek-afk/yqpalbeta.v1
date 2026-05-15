import argparse
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Seed one canonical model-patient and prediction for demo walkthroughs.")
    parser.add_argument("--email", required=True, help="Existing user email that will own the demo records")
    parser.add_argument("--cancer-type", default="CRC", choices=["CRC", "Lung"], help="Cancer type to seed")
    parser.add_argument("--drug", default=None, help="Optional single drug to request; defaults to first available for cancer type")
    return parser.parse_args()


def _build_demo_payload(cancer_type: str, schema: dict) -> dict:
    cancer_cfg = (schema.get("cancer_types") or {}).get(cancer_type) or {}
    clinical = {"age_years": 60, "gender_male": 1, "stage_ord": 3}

    input_features = list(cancer_cfg.get("input_features") or [])
    immune_features = [f for f in input_features if "quanTIseq" in f]
    gene_features = [f for f in input_features if f not in set(cancer_cfg.get("clinical_features") or []) and "quanTIseq" not in f]

    immune = {}
    for index, feature in enumerate(immune_features[:4]):
        immune[feature] = round(0.05 + (index * 0.04), 2)

    genes = {}
    for feature in gene_features[:8]:
        genes[feature] = 1

    return {
        "clinical": clinical,
        "immune": immune,
        "genes": genes,
        "msi": {},
    }


def main() -> int:
    args = parse_args()

    from app.core.database import SessionLocal
    from app.core.model_schema import get_model_schema
    from app.models import User
    from app.services.model_patient_service import ModelPatientService

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == args.email).first()
        if user is None:
            print(f"Demo AI seed failed: user not found for email {args.email}")
            return 1

        schema = get_model_schema()
        cancer_cfg = (schema.get("cancer_types") or {}).get(args.cancer_type) or {}
        available_drugs = list(cancer_cfg.get("available_drugs") or [])
        if not available_drugs:
            print(f"Demo AI seed failed: no available drugs configured for cancer type {args.cancer_type}")
            return 1

        selected_drug = args.drug or available_drugs[0]
        if selected_drug not in available_drugs:
            print(f"Demo AI seed failed: drug {selected_drug} is not valid for cancer type {args.cancer_type}")
            return 1

        current_user = {
            "user_id": user.id,
            "roles": [role.name for role in user.roles],
            "user_role": user.role.value,
        }

        demo_payload = _build_demo_payload(args.cancer_type, schema)
        model_patient = ModelPatientService.create_model_patient(
            db,
            current_user,
            cancer_type=args.cancer_type,
            clinical=demo_payload["clinical"],
            immune=demo_payload["immune"],
            genes=demo_payload["genes"],
            msi=demo_payload["msi"],
        )
        prediction, results = ModelPatientService.create_model_prediction(
            db,
            current_user,
            model_patient_id=model_patient.id,
            drugs=[selected_drug],
        )

        print(
            f"Demo AI seed complete: user_id={user.id} model_patient_id={model_patient.id} "
            f"prediction_id={prediction.id} cancer_type={args.cancer_type} drug={selected_drug}"
        )
        print(f"Results: {results}")
        return 0
    except Exception as exc:
        print(f"Demo AI seed failed: {exc}")
        return 1
    finally:
        db.close()


if __name__ == "__main__":
    raise SystemExit(main())
