import streamlit as st
import duckdb
import yaml
import pandas as pd

st.set_page_config(page_title="Credit Risk Ontology Chatbot", layout="wide")
st.title("Credit Risk Ontology & Semantic Chatbot")
st.caption("Ask questions in plain English—answers are governed strictly by your YAML Ontology.")

# 1. Load Data & Ontology
con = duckdb.connect(":memory:")
con.execute("CREATE TABLE borrowers AS SELECT * FROM 'data/borrowers.csv'")
con.execute("CREATE TABLE loans AS SELECT * FROM 'data/loans.csv'")

with open("ontology/credit_risk_ontology.yaml", "r") as f:
    ontology = yaml.safe_load(f)

# 2. Sidebar: Show Governance Rules & Sample Prompts
with st.sidebar:
    st.header("Active Ontology Blueprint")
    st.markdown("**Entities:** `Borrower` $\\rightarrow$ `Loan` (1:Many)")
    st.markdown("**Governed Rule:** Excludes `PAID_OFF` loans automatically.")
    with st.expander("View Raw Ontology YAML"):
        st.code(yaml.dump(ontology), language="yaml")

st.markdown("**Try clicking or typing one of these questions:**")
col1, col2, col3 = st.columns(3)
sample_q = None
if col1.button("What is our bad debt exposure by sector?"):
    sample_q = "What is our bad debt exposure by sector?"
if col2.button("Show exposure for High Risk borrowers"):
    sample_q = "Show exposure for High Risk borrowers"
if col3.button("Which client has the highest projected write-off?"):
    sample_q = "Which client has the highest projected write-off?"

user_q = st.chat_input("Ask a credit risk question...") or sample_q

# 3. Deterministic Ontology Semantic Engine
if user_q:
    st.chat_message("user").write(user_q)
    q = user_q.lower()

    # Detect Metric via Ontology Synonyms
    if any(w in q for w in ["expected loss", "bad debt", "write-off", "write off", "credit loss"]):
        metric_name = "Expected Loss (EL)"
        metric_sql = "ROUND(SUM(l.loan_amount * l.probability_of_default * l.loss_given_default), 2) AS expected_loss_usd"
        rule_used = "Metric: `Expected_Loss` (`EAD * PD * LGD`) | Filter: `loan_status = 'ACTIVE'`"
    else:
        metric_name = "Exposure at Default (EAD)"
        metric_sql = "SUM(l.loan_amount) AS total_exposure_usd"
        rule_used = "Metric: `Total_Exposure` (`SUM(loan_amount)`) | Filter: `loan_status = 'ACTIVE'`"

    # Detect Group By Dimension via Ontology Synonyms
    if any(w in q for w in ["sector", "industry", "vertical", "business line"]):
        dim_col = "b.industry AS sector"
        group_by = "GROUP BY b.industry ORDER BY 2 DESC"
        dim_note = "Grouped by `Borrower.Industry` (synonym matched)"
    elif any(w in q for w in ["tier", "rating", "risk level"]):
        dim_col = "b.credit_tier"
        group_by = "GROUP BY b.credit_tier ORDER BY 2 DESC"
        dim_note = "Grouped by `Borrower.Credit_Tier`"
    else:
        dim_col = "b.borrower_name AS client, b.industry AS sector, b.credit_tier"
        group_by = "GROUP BY b.borrower_name, b.industry, b.credit_tier ORDER BY 4 DESC"
        dim_note = "Grouped by `Borrower.Borrower_Name`"

    # Detect High Risk Filter via Ontology Rules
    where_clause = "WHERE l.loan_status = 'ACTIVE'"
    if "high risk" in q or "tier 3" in q:
        where_clause += " AND b.credit_tier = 'Tier 3'"
        dim_note += " | Filter: `High Risk` $\\rightarrow$ `Tier 3`"

    sql = f"""
    SELECT {dim_col}, {metric_sql}
    FROM loans l
    JOIN borrowers b ON l.borrower_id = b.borrower_id
    {where_clause}
    {group_by}
    """

    df = con.execute(sql).df()

    with st.chat_message("assistant"):
        st.subheader(f"Results: {metric_name}")
        st.dataframe(df, use_container_width=True)
        if len(df) > 1:
            st.bar_chart(df.set_index(df.columns[0])[df.columns[-1]])

        with st.expander("Ontology Audit Trail & SQL Transparency", expanded=True):
            st.markdown(f"- **Join Path:** `BORROWER_HOLDS_LOANS` (`borrowers.borrower_id = loans.borrower_id`)")
            st.markdown(f"- **Governance Applied:** {rule_used}")
            st.markdown(f"- **Semantic Mapping:** {dim_note}")
            st.code(sql.strip(), language="sql")
