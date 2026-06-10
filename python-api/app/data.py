from __future__ import annotations

from typing import Literal, TypedDict


Region = Literal["North", "South", "East", "West"]
Segment = Literal["Enterprise", "Mid-Market", "SMB"]
Category = Literal["Hardware", "Software", "Services"]


class Customer(TypedDict):
    id: str
    name: str
    segment: Segment
    region: Region


class Product(TypedDict):
    id: str
    name: str
    category: Category
    price: int


class Sale(TypedDict):
    id: str
    customerId: str
    productId: str
    quantity: int
    soldAt: str


CUSTOMERS: list[Customer] = [
    {"id": "cus_1001", "name": "Northstar Health", "segment": "Enterprise", "region": "North"},
    {"id": "cus_1002", "name": "Brightline Retail", "segment": "Mid-Market", "region": "East"},
    {"id": "cus_1003", "name": "Civic Labs", "segment": "SMB", "region": "West"},
    {"id": "cus_1004", "name": "Atlas Manufacturing", "segment": "Enterprise", "region": "South"},
    {"id": "cus_1005", "name": "Juniper Finance", "segment": "Mid-Market", "region": "North"},
]

PRODUCTS: list[Product] = [
    {"id": "prd_2001", "name": "Insight Platform", "category": "Software", "price": 2400},
    {"id": "prd_2002", "name": "Edge Gateway", "category": "Hardware", "price": 850},
    {"id": "prd_2003", "name": "Implementation Sprint", "category": "Services", "price": 5200},
    {"id": "prd_2004", "name": "Analytics Add-on", "category": "Software", "price": 780},
    {"id": "prd_2005", "name": "Support Retainer", "category": "Services", "price": 1600},
]

SALES: list[Sale] = [
    {"id": "sale_3001", "customerId": "cus_1001", "productId": "prd_2001", "quantity": 6, "soldAt": "2026-01-11"},
    {"id": "sale_3002", "customerId": "cus_1002", "productId": "prd_2004", "quantity": 12, "soldAt": "2026-01-22"},
    {"id": "sale_3003", "customerId": "cus_1004", "productId": "prd_2003", "quantity": 3, "soldAt": "2026-02-04"},
    {"id": "sale_3004", "customerId": "cus_1003", "productId": "prd_2002", "quantity": 4, "soldAt": "2026-02-17"},
    {"id": "sale_3005", "customerId": "cus_1005", "productId": "prd_2005", "quantity": 7, "soldAt": "2026-03-02"},
    {"id": "sale_3006", "customerId": "cus_1001", "productId": "prd_2003", "quantity": 2, "soldAt": "2026-03-19"},
    {"id": "sale_3007", "customerId": "cus_1004", "productId": "prd_2001", "quantity": 5, "soldAt": "2026-04-08"},
    {"id": "sale_3008", "customerId": "cus_1002", "productId": "prd_2002", "quantity": 10, "soldAt": "2026-04-26"},
    {"id": "sale_3009", "customerId": "cus_1005", "productId": "prd_2004", "quantity": 9, "soldAt": "2026-05-07"},
    {"id": "sale_3010", "customerId": "cus_1003", "productId": "prd_2005", "quantity": 3, "soldAt": "2026-05-20"},
    {"id": "sale_3011", "customerId": "cus_1001", "productId": "prd_2004", "quantity": 14, "soldAt": "2026-06-01"},
    {"id": "sale_3012", "customerId": "cus_1004", "productId": "prd_2002", "quantity": 8, "soldAt": "2026-06-06"},
]
