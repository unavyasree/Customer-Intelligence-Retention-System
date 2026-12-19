
from sqlalchemy.orm import Session

from app.models import Customer, PredictionHistory
from app.services.churn_service import predict_churn
from app.services.segmentation_service import predict_segment


def predict_and_save_customer(customer_data: dict, db: Session):

    try:
        # Separate customer ID from ML input features
        customer_id = customer_data.get("customer_id")

        model_input = {
            key: value
            for key, value in customer_data.items()
            if key != "customer_id"
        }

        # Generate predictions
        churn_result = predict_churn(model_input)
        segment_result = predict_segment(model_input)

        customer_segment = segment_result["customer_segment"]

        # Find existing customer or create a new record
        customer = None

        if customer_id:
            customer = db.query(Customer).filter(
                Customer.customer_id == customer_id
            ).first()

        if customer is None:
            customer = Customer(
                customer_id=customer_id,
                **model_input,
                customer_segment=customer_segment
            )
            db.add(customer)
        else:
            for key, value in model_input.items():
                setattr(customer, key, value)

            customer.customer_segment = customer_segment

        # Ensure customer has a database ID
        db.flush()

        # Save prediction history
        prediction = PredictionHistory(
            customer_record_id=customer.id,
            churn_probability=churn_result["churn_probability"],
            predicted_churn=churn_result["predicted_churn"],
            risk_category=churn_result["risk_category"],
            customer_segment=customer_segment
        )

        db.add(prediction)
        db.commit()

        return {
            "customer_id": customer.customer_id,
            "churn_probability": churn_result["churn_probability"],
            "predicted_churn": churn_result["predicted_churn"],
            "risk_category": churn_result["risk_category"],
            "customer_segment": customer_segment,
            "decision_threshold": churn_result["decision_threshold"],
            "message": "Customer prediction completed and saved successfully"
        }

    except Exception:
        db.rollback()
        raise
