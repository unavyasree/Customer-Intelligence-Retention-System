
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import Customer

db: Session = SessionLocal()

try:
    test_customer = Customer(
        customer_id="TEST001",
        gender="Female",
        SeniorCitizen=0,
        Partner="Yes",
        Dependents="No",
        tenure=12,
        PhoneService="Yes",
        MultipleLines="No",
        InternetService="DSL",
        OnlineSecurity="Yes",
        OnlineBackup="No",
        DeviceProtection="No",
        TechSupport="No",
        StreamingTV="No",
        StreamingMovies="No",
        Contract="Month-to-month",
        PaperlessBilling="Yes",
        PaymentMethod="Electronic check",
        MonthlyCharges=55.5,
        TotalCharges=666.0,
        customer_segment=2
    )

    db.add(test_customer)
    db.commit()
    db.refresh(test_customer)

    print("Customer inserted successfully!")
    print("Customer ID:", test_customer.customer_id)
    print("Database Record ID:", test_customer.id)

    retrieved_customer = db.query(Customer).filter(
        Customer.customer_id == "TEST001"
    ).first()

    print("\nCustomer retrieved successfully!")
    print("Tenure:", retrieved_customer.tenure)
    print("Monthly Charges:", retrieved_customer.MonthlyCharges)

except Exception as error:
    db.rollback()
    print("Database operation failed!")
    print(error)

finally:
    db.close()
