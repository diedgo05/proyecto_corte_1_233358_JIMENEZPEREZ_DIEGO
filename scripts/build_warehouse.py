"""
build_warehouse.py
Construye el warehouse.duckdb con esquema estrella sobre Telco Customer Churn.
Ejecutar desde la raíz del proyecto:
    python scripts/build_warehouse.py
"""

import duckdb
import pandas as pd
import numpy as np
from pathlib import Path

ROOT = Path(__file__).parent.parent
CSV_PATH = ROOT / "data" / "WA_Fn-UseC_-Telco-Customer-Churn.csv"
DB_PATH = ROOT / "warehouse.duckdb"


def load_and_clean(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["TotalCharges"] = pd.to_numeric(
        df["TotalCharges"].astype(str).str.strip(), errors="coerce"
    )
    # Los 11 NaN son clientes con tenure=0 — los eliminamos (misma decisión del EDA)
    df = df.dropna(subset=["TotalCharges"]).reset_index(drop=True)
    df["SeniorCitizen"] = df["SeniorCitizen"].map({0: "No", 1: "Yes"})
    df["Churn_bin"] = (df["Churn"] == "Yes").astype(int)
    return df


def build_tenure_group(tenure: int) -> str:
    if tenure <= 12:
        return "0-12 meses"
    elif tenure <= 24:
        return "13-24 meses"
    elif tenure <= 48:
        return "25-48 meses"
    else:
        return "49+ meses"


def build_dimensions(df: pd.DataFrame):
    # dim_demographics
    demo_cols = ["gender", "SeniorCitizen", "Partner", "Dependents"]
    dim_demo = (
        df[demo_cols]
        .drop_duplicates()
        .reset_index(drop=True)
        .reset_index()
        .rename(columns={"index": "demo_id"})
    )
    dim_demo["demo_id"] = dim_demo["demo_id"] + 1

    # dim_contract
    contract_cols = ["Contract", "PaperlessBilling", "PaymentMethod"]
    dim_contract = (
        df[contract_cols]
        .drop_duplicates()
        .reset_index(drop=True)
        .reset_index()
        .rename(columns={"index": "contract_id"})
    )
    dim_contract["contract_id"] = dim_contract["contract_id"] + 1

    # dim_services
    service_cols = [
        "PhoneService", "MultipleLines", "InternetService",
        "OnlineSecurity", "OnlineBackup", "DeviceProtection",
        "TechSupport", "StreamingTV", "StreamingMovies"
    ]
    dim_services = (
        df[service_cols]
        .drop_duplicates()
        .reset_index(drop=True)
        .reset_index()
        .rename(columns={"index": "service_id"})
    )
    dim_services["service_id"] = dim_services["service_id"] + 1

    return dim_demo, dim_contract, dim_services


def build_fact(df, dim_demo, dim_contract, dim_services):
    # Merge para obtener FKs
    df2 = df.copy()
    df2["tenure_group"] = df2["tenure"].apply(build_tenure_group)

    demo_cols = ["gender", "SeniorCitizen", "Partner", "Dependents"]
    contract_cols = ["Contract", "PaperlessBilling", "PaymentMethod"]
    service_cols = [
        "PhoneService", "MultipleLines", "InternetService",
        "OnlineSecurity", "OnlineBackup", "DeviceProtection",
        "TechSupport", "StreamingTV", "StreamingMovies"
    ]

    df2 = df2.merge(dim_demo, on=demo_cols, how="left")
    df2 = df2.merge(dim_contract, on=contract_cols, how="left")
    df2 = df2.merge(dim_services, on=service_cols, how="left")

    fact = df2[[
        "customerID", "demo_id", "contract_id", "service_id",
        "tenure", "MonthlyCharges", "TotalCharges", "Churn_bin"
    ]].rename(columns={
        "customerID": "customer_id",
        "MonthlyCharges": "monthly_charges",
        "TotalCharges": "total_charges",
        "Churn_bin": "churn"
    }).reset_index(drop=True)

    fact.insert(0, "fact_id", range(1, len(fact) + 1))
    return fact


def write_to_duckdb(dim_demo, dim_contract, dim_services, fact, db_path):
    if db_path.exists():
        db_path.unlink()

    con = duckdb.connect(str(db_path))

    con.execute("""
        CREATE TABLE dim_demographics (
            demo_id       INTEGER PRIMARY KEY,
            gender        VARCHAR(10),
            senior_citizen VARCHAR(3),
            partner       VARCHAR(3),
            dependents    VARCHAR(3)
        )
    """)

    con.execute("""
        CREATE TABLE dim_contract (
            contract_id      INTEGER PRIMARY KEY,
            contract_type    VARCHAR(20),
            paperless_billing VARCHAR(3),
            payment_method   VARCHAR(40)
        )
    """)

    con.execute("""
        CREATE TABLE dim_services (
            service_id          INTEGER PRIMARY KEY,
            phone_service       VARCHAR(20),
            multiple_lines      VARCHAR(30),
            internet_service    VARCHAR(20),
            online_security     VARCHAR(30),
            online_backup       VARCHAR(30),
            device_protection   VARCHAR(30),
            tech_support        VARCHAR(30),
            streaming_tv        VARCHAR(30),
            streaming_movies    VARCHAR(30)
        )
    """)

    con.execute("""
        CREATE TABLE fact_customers (
            fact_id         INTEGER PRIMARY KEY,
            customer_id     VARCHAR(20),
            demo_id         INTEGER REFERENCES dim_demographics(demo_id),
            contract_id     INTEGER REFERENCES dim_contract(contract_id),
            service_id      INTEGER REFERENCES dim_services(service_id),
            tenure          INTEGER,
            monthly_charges DECIMAL(10,2),
            total_charges   DECIMAL(10,2),
            churn           TINYINT
        )
    """)

    # Renombrar columnas para que coincidan con el schema
    dim_demo_db = dim_demo.rename(columns={
        "SeniorCitizen": "senior_citizen",
        "Partner": "partner",
        "Dependents": "dependents",
        "gender": "gender"
    })

    dim_contract_db = dim_contract.rename(columns={
        "Contract": "contract_type",
        "PaperlessBilling": "paperless_billing",
        "PaymentMethod": "payment_method"
    })

    dim_services_db = dim_services.rename(columns={
        "PhoneService": "phone_service",
        "MultipleLines": "multiple_lines",
        "InternetService": "internet_service",
        "OnlineSecurity": "online_security",
        "OnlineBackup": "online_backup",
        "DeviceProtection": "device_protection",
        "TechSupport": "tech_support",
        "StreamingTV": "streaming_tv",
        "StreamingMovies": "streaming_movies"
    })

    con.execute("INSERT INTO dim_demographics SELECT * FROM dim_demo_db")
    con.execute("INSERT INTO dim_contract SELECT * FROM dim_contract_db")
    con.execute("INSERT INTO dim_services SELECT * FROM dim_services_db")
    con.execute("INSERT INTO fact_customers SELECT * FROM fact")

    # Verificación
    for tbl in ["dim_demographics", "dim_contract", "dim_services", "fact_customers"]:
        n = con.execute(f"SELECT COUNT(*) FROM {tbl}").fetchone()[0]
        print(f"  {tbl}: {n} filas")

    con.close()


def main():
    print("Cargando CSV...")
    df = load_and_clean(CSV_PATH)
    print(f"  Dataset limpio: {len(df)} clientes")

    print("Construyendo dimensiones...")
    dim_demo, dim_contract, dim_services = build_dimensions(df)
    print(f"  dim_demographics: {len(dim_demo)} combinaciones únicas")
    print(f"  dim_contract:     {len(dim_contract)} combinaciones únicas")
    print(f"  dim_services:     {len(dim_services)} combinaciones únicas")

    print("Construyendo tabla de hechos...")
    fact = build_fact(df, dim_demo, dim_contract, dim_services)
    print(f"  fact_customers: {len(fact)} filas")

    print(f"Escribiendo en {DB_PATH}...")
    write_to_duckdb(dim_demo, dim_contract, dim_services, fact, DB_PATH)

    print("Warehouse construido correctamente.")


if __name__ == "__main__":
    main()
