"""
warehouse.py
Conexión a DuckDB y todas las consultas OLAP sobre el warehouse de Telco Churn.
"""

import duckdb
from pathlib import Path

ROOT = Path(__file__).parent.parent
DB_PATH = ROOT / "warehouse.duckdb"


def get_connection():
    return duckdb.connect(str(DB_PATH), read_only=True)


# ─────────────────────────────────────────────────────────
# ROLL-UP: churn rate por contrato → tenure_group → total
# ─────────────────────────────────────────────────────────
def olap_rollup(level: str = "contract"):
    con = get_connection()

    if level == "contract":
        query = """
            SELECT
                dc.contract_type,
                COUNT(*) AS total_clientes,
                SUM(f.churn) AS total_churn,
                ROUND(AVG(f.churn) * 100, 2) AS churn_rate_pct,
                ROUND(AVG(f.monthly_charges), 2) AS avg_monthly,
                ROUND(SUM(f.total_charges), 2) AS total_revenue
            FROM fact_customers f
            JOIN dim_contract dc ON f.contract_id = dc.contract_id
            GROUP BY dc.contract_type
            ORDER BY churn_rate_pct DESC
        """
    elif level == "tenure_group":
        query = """
            SELECT
                CASE
                    WHEN f.tenure <= 12 THEN '0-12 meses'
                    WHEN f.tenure <= 24 THEN '13-24 meses'
                    WHEN f.tenure <= 48 THEN '25-48 meses'
                    ELSE '49+ meses'
                END AS tenure_group,
                COUNT(*) AS total_clientes,
                SUM(f.churn) AS total_churn,
                ROUND(AVG(f.churn) * 100, 2) AS churn_rate_pct,
                ROUND(AVG(f.monthly_charges), 2) AS avg_monthly
            FROM fact_customers f
            GROUP BY tenure_group
            ORDER BY MIN(f.tenure)
        """
    elif level == "total":
        query = """
            SELECT
                'TOTAL' AS nivel,
                COUNT(*) AS total_clientes,
                SUM(f.churn) AS total_churn,
                ROUND(AVG(f.churn) * 100, 2) AS churn_rate_pct,
                ROUND(SUM(f.total_charges), 2) AS total_revenue
            FROM fact_customers f
        """
    else:
        con.close()
        raise ValueError(f"Nivel no válido: {level}")

    result = con.execute(query).df().to_dict(orient="records")
    con.close()
    return result


# ─────────────────────────────────────────────────────────
# DRILL-DOWN: internet → online_security → streaming
# ─────────────────────────────────────────────────────────
def olap_drilldown(level: str = "internet", filter_internet: str = None):
    con = get_connection()

    if level == "internet":
        query = """
            SELECT
                ds.internet_service,
                COUNT(*) AS total_clientes,
                SUM(f.churn) AS total_churn,
                ROUND(AVG(f.churn) * 100, 2) AS churn_rate_pct,
                ROUND(AVG(f.monthly_charges), 2) AS avg_monthly
            FROM fact_customers f
            JOIN dim_services ds ON f.service_id = ds.service_id
            GROUP BY ds.internet_service
            ORDER BY total_clientes DESC
        """
    elif level == "security":
        where = f"WHERE ds.internet_service = '{filter_internet}'" if filter_internet else ""
        query = f"""
            SELECT
                ds.internet_service,
                ds.online_security,
                COUNT(*) AS total_clientes,
                SUM(f.churn) AS total_churn,
                ROUND(AVG(f.churn) * 100, 2) AS churn_rate_pct
            FROM fact_customers f
            JOIN dim_services ds ON f.service_id = ds.service_id
            {where}
            GROUP BY ds.internet_service, ds.online_security
            ORDER BY churn_rate_pct DESC
        """
    elif level == "streaming":
        where = f"WHERE ds.internet_service = '{filter_internet}'" if filter_internet else ""
        query = f"""
            SELECT
                ds.internet_service,
                ds.streaming_tv,
                ds.streaming_movies,
                COUNT(*) AS total_clientes,
                SUM(f.churn) AS total_churn,
                ROUND(AVG(f.churn) * 100, 2) AS churn_rate_pct
            FROM fact_customers f
            JOIN dim_services ds ON f.service_id = ds.service_id
            {where}
            GROUP BY ds.internet_service, ds.streaming_tv, ds.streaming_movies
            ORDER BY churn_rate_pct DESC
        """
    else:
        con.close()
        raise ValueError(f"Nivel no válido: {level}")

    result = con.execute(query).df().to_dict(orient="records")
    con.close()
    return result


# ─────────────────────────────────────────────────────────
# SLICE: fijar un segmento demográfico
# ─────────────────────────────────────────────────────────
def olap_slice(senior: str = "Yes"):
    con = get_connection()
    query = f"""
        SELECT
            dc.contract_type,
            ds.internet_service,
            COUNT(*) AS total_clientes,
            SUM(f.churn) AS total_churn,
            ROUND(AVG(f.churn) * 100, 2) AS churn_rate_pct,
            ROUND(AVG(f.monthly_charges), 2) AS avg_monthly,
            ROUND(AVG(f.total_charges), 2) AS avg_total
        FROM fact_customers f
        JOIN dim_demographics dd ON f.demo_id = dd.demo_id
        JOIN dim_contract dc ON f.contract_id = dc.contract_id
        JOIN dim_services ds ON f.service_id = ds.service_id
        WHERE dd.senior_citizen = '{senior}'
        GROUP BY dc.contract_type, ds.internet_service
        ORDER BY churn_rate_pct DESC
    """
    result = con.execute(query).df().to_dict(orient="records")
    con.close()
    return result


# ─────────────────────────────────────────────────────────
# DICE: filtro en múltiples dimensiones simultáneamente
# ─────────────────────────────────────────────────────────
def olap_dice(contract_types: list, internet_services: list):
    con = get_connection()
    ct_str = ", ".join(f"'{c}'" for c in contract_types)
    is_str = ", ".join(f"'{i}'" for i in internet_services)
    query = f"""
        SELECT
            dc.contract_type,
            ds.internet_service,
            dc.payment_method,
            COUNT(*) AS total_clientes,
            SUM(f.churn) AS total_churn,
            ROUND(AVG(f.churn) * 100, 2) AS churn_rate_pct,
            ROUND(AVG(f.monthly_charges), 2) AS avg_monthly,
            ROUND(SUM(f.total_charges), 2) AS total_revenue
        FROM fact_customers f
        JOIN dim_contract dc ON f.contract_id = dc.contract_id
        JOIN dim_services ds ON f.service_id = ds.service_id
        WHERE dc.contract_type IN ({ct_str})
          AND ds.internet_service IN ({is_str})
        GROUP BY dc.contract_type, ds.internet_service, dc.payment_method
        ORDER BY churn_rate_pct DESC
    """
    result = con.execute(query).df().to_dict(orient="records")
    con.close()
    return result


# ─────────────────────────────────────────────────────────
# MÉTRICAS GENERALES PARA EL DASHBOARD
# ─────────────────────────────────────────────────────────
def get_summary_metrics():
    con = get_connection()
    q = """
        SELECT
            COUNT(*) AS total_clientes,
            SUM(churn) AS total_churn,
            ROUND(AVG(churn)*100, 2) AS churn_rate_pct,
            ROUND(AVG(monthly_charges), 2) AS avg_monthly,
            ROUND(SUM(total_charges), 2) AS total_revenue,
            ROUND(AVG(tenure), 1) AS avg_tenure
        FROM fact_customers
    """
    row = con.execute(q).df().to_dict(orient="records")[0]

    churn_by_contract = con.execute("""
        SELECT dc.contract_type, ROUND(AVG(f.churn)*100,2) as churn_rate
        FROM fact_customers f
        JOIN dim_contract dc ON f.contract_id = dc.contract_id
        GROUP BY dc.contract_type
        ORDER BY churn_rate DESC
    """).df().to_dict(orient="records")

    churn_by_internet = con.execute("""
        SELECT ds.internet_service, COUNT(*) as n, SUM(f.churn) as churn,
               ROUND(AVG(f.churn)*100,2) as churn_rate
        FROM fact_customers f
        JOIN dim_services ds ON f.service_id = ds.service_id
        GROUP BY ds.internet_service
        ORDER BY churn_rate DESC
    """).df().to_dict(orient="records")

    con.close()
    return {
        "summary": row,
        "churn_by_contract": churn_by_contract,
        "churn_by_internet": churn_by_internet,
    }
