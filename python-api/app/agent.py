from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal, TypedDict

import pandas as pd
from langgraph.graph import END, StateGraph
from pydantic import BaseModel
from dotenv import load_dotenv
from sqlalchemy import func, select

from app.database import Customer, Product, Sale, SessionLocal, init_db
from app.schemas import Dashboard, SalesQuery

load_dotenv(Path(__file__).resolve().parents[2] / ".env")

ChartGroup = Literal["productName", "customerName", "customerRegion", "customerSegment", "productCategory"]


class AnalysisPlan(BaseModel):
    title: str
    summary: str
    chart_group_by: ChartGroup


class AgentState(TypedDict, total=False):
    request: SalesQuery
    rows: list[dict[str, Any]]
    result: dict[str, Any]
    plan: AnalysisPlan
    dashboard: dict[str, Any]
    trace: list[str]


def _joined_sales_frame(request: SalesQuery) -> tuple[pd.DataFrame, int, int]:
    init_db()
    with SessionLocal() as session:
        statement = (
            select(
                Sale.id.label("id"),
                Sale.customer_id.label("customerId"),
                Sale.product_id.label("productId"),
                Sale.quantity.label("quantity"),
                Sale.sold_at.label("soldAt"),
                Customer.name.label("customerName"),
                Customer.segment.label("customerSegment"),
                Customer.region.label("customerRegion"),
                Product.name.label("productName"),
                Product.category.label("productCategory"),
                Product.price.label("unitPrice"),
            )
            .join(Customer, Sale.customer_id == Customer.id)
            .join(Product, Sale.product_id == Product.id)
        )

        if request.customerId:
            statement = statement.where(Sale.customer_id == request.customerId)
        if request.productId:
            statement = statement.where(Sale.product_id == request.productId)
        if request.region:
            statement = statement.where(Customer.region == request.region)
        if request.segment:
            statement = statement.where(Customer.segment == request.segment)

        rows = [dict(row._mapping) for row in session.execute(statement).all()]
        customer_count = session.scalar(select(func.count(Customer.id))) or 0
        product_count = session.scalar(select(func.count(Product.id))) or 0

    frame = pd.DataFrame(rows)
    if frame.empty:
        return frame, customer_count, product_count

    frame["soldAt"] = frame["soldAt"].astype(str)
    frame["revenue"] = frame["quantity"] * frame["unitPrice"]
    return frame, customer_count, product_count


def _customers_and_products() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    init_db()
    with SessionLocal() as session:
        customers = [
            {"id": item.id, "name": item.name, "segment": item.segment, "region": item.region}
            for item in session.scalars(select(Customer).order_by(Customer.id))
        ]
        products = [
            {"id": item.id, "name": item.name, "category": item.category, "price": item.price}
            for item in session.scalars(select(Product).order_by(Product.id))
        ]
    return customers, products


def _empty_sales_frame() -> pd.DataFrame:
    return pd.DataFrame(
        columns=[
            "id",
            "customerId",
            "productId",
            "quantity",
            "soldAt",
            "customerName",
            "customerSegment",
            "customerRegion",
            "productName",
            "productCategory",
            "unitPrice",
            "revenue",
        ]
    )


def _group_revenue(frame: pd.DataFrame, column: str) -> list[dict[str, Any]]:
    if frame.empty:
        return []

    grouped = frame.groupby(column, as_index=False)["revenue"].sum().sort_values("revenue", ascending=False)
    return [{"label": str(row[column]), "revenue": float(row["revenue"])} for _, row in grouped.iterrows()]


def _fallback_plan(query: str) -> AnalysisPlan:
    lowered = query.lower()
    if "region" in lowered:
        return AnalysisPlan(
            title="Revenue by region",
            summary="Revenue is grouped by customer region from the joined Python analytics workflow.",
            chart_group_by="customerRegion",
        )
    if "customer" in lowered:
        return AnalysisPlan(
            title="Top customers by revenue",
            summary="Customers are ranked by revenue after joining sales to customer and product records.",
            chart_group_by="customerName",
        )
    if "segment" in lowered:
        return AnalysisPlan(
            title="Revenue by segment",
            summary="Revenue is grouped by customer segment from the Python LangGraph pipeline.",
            chart_group_by="customerSegment",
        )
    if "category" in lowered:
        return AnalysisPlan(
            title="Revenue by product category",
            summary="Product categories are compared using joined sales and product pricing data.",
            chart_group_by="productCategory",
        )
    return AnalysisPlan(
        title="Revenue by product",
        summary="Products are ranked by revenue after the Python service joins sales IDs to source records.",
        chart_group_by="productName",
    )


def _load_data(state: AgentState) -> AgentState:
    request = state["request"]
    frame, customer_count, product_count = _joined_sales_frame(request)
    if frame.empty:
        frame = _empty_sales_frame()
    rows = frame.sort_values("soldAt", ascending=False).to_dict(orient="records")

    result = {
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "totals": {
            "customers": customer_count,
            "products": product_count,
            "sales": len(rows),
            "revenue": float(frame["revenue"].sum()) if not frame.empty else 0,
            "units": int(frame["quantity"].sum()) if not frame.empty else 0,
        },
        "topCustomers": _group_revenue(frame, "customerName")[:5],
        "revenueByProduct": _group_revenue(frame, "productName"),
        "revenueByRegion": _group_revenue(frame, "customerRegion"),
        "rows": rows,
    }

    return {
        **state,
        "rows": rows,
        "result": result,
        "trace": [*state.get("trace", []), "LangGraph load_data: queried relational DB and joined customers, products, and sales."],
    }


def _plan_analysis(state: AgentState) -> AgentState:
    request = state["request"]
    api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GOOGLE_GENERATIVE_AI_API_KEY")
    use_llm = os.getenv("PYTHON_AI_USE_LLM", "true").lower() != "false"
    plan = _fallback_plan(request.query)

    if api_key and use_llm:
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI

            model = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0, google_api_key=api_key)
            response = model.invoke(
                """
Return only JSON for this sales analytics request.
Allowed chart_group_by values:
productName, customerName, customerRegion, customerSegment, productCategory.

JSON shape:
{"title": "...", "summary": "...", "chart_group_by": "..."}

User request:
"""
                + request.query
            )
            content = response.content if isinstance(response.content, str) else json.dumps(response.content)
            parsed = json.loads(content.strip().removeprefix("```json").removesuffix("```").strip())
            plan = AnalysisPlan.model_validate(parsed)
        except Exception:
            pass

    return {
        **state,
        "plan": plan,
        "trace": [*state.get("trace", []), f"LangChain plan_analysis: selected {plan.chart_group_by}."],
    }


def _build_dashboard(state: AgentState) -> AgentState:
    plan = state["plan"]
    result = state["result"]
    rows = state["rows"]
    frame = pd.DataFrame(rows)
    chart = _group_revenue(frame, plan.chart_group_by)

    dashboard = Dashboard(
        title=plan.title,
        summary=plan.summary,
        totals=result["totals"],
        chart=[{"label": item["label"], "value": item["revenue"]} for item in chart],
        rows=[
            {
                "id": row["id"],
                "date": row["soldAt"],
                "customer": row["customerName"],
                "product": row["productName"],
                "region": row["customerRegion"],
                "quantity": row["quantity"],
                "revenue": row["revenue"],
            }
            for row in rows[:8]
        ],
    ).model_dump()

    return {
        **state,
        "dashboard": dashboard,
        "trace": [*state.get("trace", []), "LangGraph build_dashboard: produced GenUI-ready JSON."],
    }


def build_sales_graph():
    graph = StateGraph(AgentState)
    graph.add_node("load_data", _load_data)
    graph.add_node("plan_analysis", _plan_analysis)
    graph.add_node("build_dashboard", _build_dashboard)
    graph.set_entry_point("load_data")
    graph.add_edge("load_data", "plan_analysis")
    graph.add_edge("plan_analysis", "build_dashboard")
    graph.add_edge("build_dashboard", END)
    return graph.compile()


SALES_GRAPH = build_sales_graph()


def analyze_sales(request: SalesQuery) -> dict[str, Any]:
    state = SALES_GRAPH.invoke({"request": request, "trace": []})
    customers, products = _customers_and_products()
    return {
        "customers": customers,
        "products": products,
        "result": state["result"],
        "dashboard": state["dashboard"],
        "agentTrace": state["trace"],
    }
