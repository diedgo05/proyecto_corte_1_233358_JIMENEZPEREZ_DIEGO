"""
routers/olap.py
"""
from fastapi import APIRouter, Query, HTTPException
from typing import List
from backend.warehouse import olap_rollup, olap_drilldown, olap_slice, olap_dice, get_summary_metrics

router = APIRouter(prefix="/olap")


@router.get("/summary")
def summary():
    return get_summary_metrics()


@router.get("/rollup")
def rollup(level: str = Query("contract", enum=["contract", "tenure_group", "total"])):
    """
    Roll-Up: sube en la jerarquía de análisis.
    - contract: agrupa por tipo de contrato
    - tenure_group: agrupa por rango de permanencia
    - total: agrega todo
    """
    return olap_rollup(level)


@router.get("/drilldown")
def drilldown(
    level: str = Query("internet", enum=["internet", "security", "streaming"]),
    filter_internet: str = Query(None)
):
    """
    Drill-Down: baja en la jerarquía de servicios.
    - internet: nivel categoría de internet
    - security: incluye online_security (filtrar por internet con filter_internet)
    - streaming: incluye streaming_tv y streaming_movies
    """
    return olap_drilldown(level, filter_internet)


@router.get("/slice")
def slice_op(senior: str = Query("Yes", enum=["Yes", "No"])):
    """
    Slice: fija la dimensión demográfica senior_citizen.
    Analiza churn_rate por contrato x internet solo para ese segmento.
    """
    return olap_slice(senior)


@router.get("/dice")
def dice(
    contract_types: List[str] = Query(["Month-to-month"]),
    internet_services: List[str] = Query(["Fiber optic"])
):
    """
    Dice: filtro simultáneo en contrato e internet.
    Ej: ?contract_types=Month-to-month&contract_types=One+year&internet_services=Fiber+optic
    """
    if not contract_types or not internet_services:
        raise HTTPException(status_code=400, detail="Debes especificar al menos un contrato y un servicio de internet")
    return olap_dice(contract_types, internet_services)
