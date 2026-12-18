# credit-risk-ontology
# Commercial Credit Risk Ontology & Semantic Chatbot

https://credit-risk-ontology.streamlit.app/

## Project Overview
Enterprise AI chatbots often hallucinate when querying financial databases directly via raw Text-to-SQL—frequently guessing table joins or including closed/invalid accounts in regulated metrics. 

This project demonstrates a **Semantic Ontology-First Architecture** (similar to ThoughtSpot's Ontology Graph and TML semantic layer). By decoupling business definitions, synonyms, and compliance filters into a governed YAML ontology, business users can ask plain-English credit risk questions and receive deterministic, auditable answers.

---

## Ontology & Entity-Relationship Blueprint
The semantic layer defines two core entities (`Borrower` and `Loan`), a governed one-to-many join path, and standardized risk formulas:

```mermaid
erDiagram
    BORROWER ||--o{ LOAN : "BORROWER_HOLDS_LOANS"
    BORROWER {
        string borrower_id PK
        string borrower_name
        string industry "Synonyms: sector, vertical, business line"
        string credit_tier "Tier 1 (Prime) to Tier 3 (High Risk)"
    }
    LOAN {
        string loan_id PK
        string borrower_id FK
        float loan_amount "Exposure at Default (EAD)"
        float probability_of_default "PD"
        float loss_given_default "LGD"
        string loan_status "Rule: Exclude PAID_OFF facilities"
    }
