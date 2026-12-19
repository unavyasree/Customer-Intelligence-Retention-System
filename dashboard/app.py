
import streamlit as st
from api_client import check_api_connection

# Page configuration
st.set_page_config(
    page_title="Customer Intelligence & Retention System",
    page_icon="📊",
    layout="wide"
)

# Dashboard title
st.title("Customer Intelligence & Retention System")

st.markdown(
    "### AI-Powered Customer Segmentation and Churn Prediction"
)

st.divider()
# Backend API Connection Status
api_status = check_api_connection()

if api_status["status"] == "healthy":
    st.sidebar.success("Backend Connected")
else:
    st.sidebar.error("Backend Disconnected")
    st.sidebar.caption(api_status["message"])
# Sidebar navigation
st.sidebar.title("Navigation")

page = st.sidebar.selectbox(
    "Select a section",
    [
        "Overview",
        "Customer Segmentation",
        "Churn Analytics",
        "Explainability",
        "Retention Insights",
        "Customer Records"
    ]
)

# Page content
if page == "Overview":
    st.header("Dashboard Overview")
    st.write("Welcome to the Customer Intelligence & Retention System.")

    from api_client import get_overview_data

    data = get_overview_data()

    if "error" in data:
        st.error("Unable to load dashboard statistics.")
        st.write(data["error"])

    else:
        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Total Customers",
            data["total_customers"]
        )

        col2.metric(
            "Total Predictions",
            data["total_predictions"]
        )

        col3.metric(
            "High-Risk Predictions",
            data["high_risk_predictions"]
        )

        col4.metric(
            "Average Churn Probability",
            f'{data["average_churn_probability"] * 100:.2f}%'
        )


elif page == "Customer Segmentation":
    st.header("Customer Segmentation")
    st.write("Explore customer groups identified using K-Means clustering.")

    from api_client import get_segment_data

    data = get_segment_data()

    if "error" in data:
        st.error("Unable to load segmentation data.")
        st.write(data["error"])

    else:
        segments = data["segments"]

        if not segments:
            st.info("No customer segmentation records available yet.")

        else:
            import pandas as pd

            df = pd.DataFrame(segments)

            col1, col2 = st.columns(2)

            col1.metric(
                "Total Segmented Customers",
                int(df["customer_count"].sum())
            )

            col2.metric(
                "Number of Clusters",
                len(df)
            )

            st.subheader("Customer Distribution by Cluster")

            st.bar_chart(
                df.set_index("cluster")["customer_count"]
            )

            st.subheader("Cluster Details")

            st.dataframe(
                df.rename(columns={
                    "cluster": "Customer Cluster",
                    "customer_count": "Number of Customers"
                }),
                use_container_width=True,
                hide_index=True
            )


elif page == "Churn Analytics":
    st.header("Churn Analytics")
    st.write("Analyze customer churn predictions and risk distribution.")

    from api_client import get_churn_data

    data = get_churn_data()

    if "error" in data:
        st.error("Unable to load churn analytics.")
        st.write(data["error"])

    else:
        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Total Predictions",
            data["total_predictions"]
        )

        col2.metric(
            "Predicted Churn",
            data["predicted_churn"]
        )

        col3.metric(
            "Predicted Non-Churn",
            data["predicted_non_churn"]
        )

        col4.metric(
            "Average Churn Probability",
            f'{data["average_churn_probability"] * 100:.2f}%'
        )

        st.divider()

        st.subheader("Customer Risk Distribution")

        risk_data = data["risk_distribution"]

        if risk_data:
            import pandas as pd

            risk_df = pd.DataFrame(risk_data)

            risk_order = ["Low", "Medium", "High"]
            risk_df["risk_category"] = pd.Categorical(
                risk_df["risk_category"],
                categories=risk_order,
                ordered=True
            )

            risk_df = risk_df.sort_values("risk_category")

            st.bar_chart(
                risk_df.set_index("risk_category")["count"]
            )

            st.subheader("Risk Category Details")

            st.dataframe(
                risk_df.rename(columns={
                    "risk_category": "Risk Category",
                    "count": "Number of Predictions"
                }),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No risk prediction records available yet.")


elif page == "Explainability":
    st.header("Model Explainability")
    st.write("Understand which customer features influence churn predictions.")

    from api_client import get_explainability_data

    data = get_explainability_data()

    if "error" in data:
        st.error("Unable to load SHAP feature importance.")
        st.write(data["error"])

    else:
        features = data["top_features"]

        if not features:
            st.info("No SHAP feature importance data available.")

        else:
            import pandas as pd

            shap_df = pd.DataFrame(features)

            st.subheader("Top 10 Churn Influencing Features")

            st.bar_chart(
                shap_df.set_index("Feature")["Mean_Absolute_SHAP"]
            )

            st.subheader("Feature Importance Details")

            shap_df = shap_df.rename(columns={
                "Feature": "Customer Feature",
                "Mean_Absolute_SHAP": "Mean Absolute SHAP Value"
            })

            st.dataframe(
                shap_df,
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                "Higher mean absolute SHAP values indicate greater "
                "influence on the model's predictions. They do not "
                "indicate whether a feature increases or decreases churn."
            )


elif page == "Retention Insights":
    st.header("Retention Insights")
    st.write("Identify customer groups that may need retention attention.")

    from api_client import get_retention_data

    data = get_retention_data()

    if "error" in data:
        st.error("Unable to load retention insights.")
        st.write(data["error"])

    else:
        risk_data = data["risk_distribution"]
        segment_data = data["segment_risk_distribution"]

        if not risk_data:
            st.info("No prediction history available yet.")

        else:
            import pandas as pd

            risk_df = pd.DataFrame(risk_data)

            st.subheader("Overall Customer Risk Distribution")

            risk_order = ["Low", "Medium", "High"]

            risk_df["risk_category"] = pd.Categorical(
                risk_df["risk_category"],
                categories=risk_order,
                ordered=True
            )

            risk_df = risk_df.sort_values("risk_category")

            col1, col2, col3 = st.columns(3)

            risk_counts = dict(
                zip(risk_df["risk_category"].astype(str),
                    risk_df["customer_count"])
            )

            col1.metric("Low Risk", risk_counts.get("Low", 0))
            col2.metric("Medium Risk", risk_counts.get("Medium", 0))
            col3.metric("High Risk", risk_counts.get("High", 0))

            st.bar_chart(
                risk_df.set_index("risk_category")["customer_count"]
            )

            st.divider()

            st.subheader("Cluster-wise Risk Distribution")

            if segment_data:
                segment_df = pd.DataFrame(segment_data)

                pivot_df = segment_df.pivot_table(
                    index="cluster",
                    columns="risk_category",
                    values="customer_count",
                    aggfunc="sum",
                    fill_value=0,
                    observed=False
                )

                st.bar_chart(pivot_df)

                st.dataframe(
                    segment_df,
                    use_container_width=True,
                    hide_index=True
                )

            else:
                st.info("No cluster-wise risk records available.")

            st.divider()

            st.subheader("Suggested Retention Strategies")

            st.markdown("""
            **High Risk**
            - Prioritize customer support and personalized follow-up.
            - Review contract and service concerns.
            - Consider suitable retention offers.

            **Medium Risk**
            - Monitor customer engagement.
            - Collect feedback about service experience.
            - Address recurring support issues.

            **Low Risk**
            - Maintain service quality.
            - Encourage positive customer engagement.
            - Monitor changes in customer behavior.
            """)

            st.caption(
                "These are proposed strategies based on risk categories, "
                "not experimentally validated outcomes."
            )


elif page == "Customer Records":
    st.header("Customer Records")
    st.write("View customer information and their latest churn predictions.")

    from api_client import get_customer_data

    data = get_customer_data()

    if "error" in data:
        st.error("Unable to load customer records.")
        st.write(data["error"])

    else:
        customers = data["customers"]

        st.metric(
            "Total Customers",
            data["total_customers"]
        )

        if customers:
            import pandas as pd

            customer_df = pd.DataFrame(customers)

            st.subheader("Customer Database")

            st.dataframe(
                customer_df,
                use_container_width=True,
                hide_index=True
            )

            st.divider()

            st.subheader("Filter Customer Records")

            risk_options = [
                "All",
                "Low",
                "Medium",
                "High",
                "Not Predicted"
            ]

            selected_risk = st.selectbox(
                "Filter by Risk Category",
                risk_options
            )

            if selected_risk != "All":
                filtered_df = customer_df[
                    customer_df["risk_category"] == selected_risk
                ]
            else:
                filtered_df = customer_df

            st.dataframe(
                filtered_df,
                use_container_width=True,
                hide_index=True
            )

            csv_data = filtered_df.to_csv(index=False).encode("utf-8")

            st.download_button(
                label="Download Customer Records CSV",
                data=csv_data,
                file_name="customer_records.csv",
                mime="text/csv"
            )

        else:
            st.info("No customer records available.")
