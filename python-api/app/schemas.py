from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


Region = Literal["North", "South", "East", "West"]
Segment = Literal["Enterprise", "Mid-Market", "SMB"]


class SalesQuery(BaseModel):
    query: str = Field(..., description="The user's natural-language analytics request.")
    customerId: str | None = None
    productId: str | None = None
    region: Region | None = None
    segment: Segment | None = None


class Totals(BaseModel):
    customers: int
    products: int
    sales: int
    revenue: float
    units: int


class ChartPoint(BaseModel):
    label: str
    value: float


class DashboardRow(BaseModel):
    id: str
    date: str
    customer: str
    product: str
    region: str
    quantity: int
    revenue: float


class Dashboard(BaseModel):
    title: str
    summary: str
    totals: Totals
    chart: list[ChartPoint]
    rows: list[DashboardRow]
