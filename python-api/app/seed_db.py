from __future__ import annotations

from datetime import date

from app.database import Customer, Product, Sale, SessionLocal, init_db


CUSTOMERS = [
    Customer(id="cus_1001", name="Northstar Health", segment="Enterprise", region="North"),
    Customer(id="cus_1002", name="Brightline Retail", segment="Mid-Market", region="East"),
    Customer(id="cus_1003", name="Civic Labs", segment="SMB", region="West"),
    Customer(id="cus_1004", name="Atlas Manufacturing", segment="Enterprise", region="South"),
    Customer(id="cus_1005", name="Juniper Finance", segment="Mid-Market", region="North"),
    Customer(id="cus_1006", name="Harbor Logistics", segment="SMB", region="East"),
    Customer(id="cus_1007", name="Summit Energy", segment="Enterprise", region="West"),
    Customer(id="cus_1008", name="Metro Education", segment="Mid-Market", region="South"),
]

PRODUCTS = [
    Product(id="prd_2001", name="Insight Platform", category="Software", price=2400),
    Product(id="prd_2002", name="Edge Gateway", category="Hardware", price=850),
    Product(id="prd_2003", name="Implementation Sprint", category="Services", price=5200),
    Product(id="prd_2004", name="Analytics Add-on", category="Software", price=780),
    Product(id="prd_2005", name="Support Retainer", category="Services", price=1600),
    Product(id="prd_2006", name="Data Quality Module", category="Software", price=1250),
]

SALES = [
    Sale(id="sale_3001", customer_id="cus_1001", product_id="prd_2001", quantity=6, sold_at=date(2026, 1, 11)),
    Sale(id="sale_3002", customer_id="cus_1002", product_id="prd_2004", quantity=12, sold_at=date(2026, 1, 22)),
    Sale(id="sale_3003", customer_id="cus_1004", product_id="prd_2003", quantity=3, sold_at=date(2026, 2, 4)),
    Sale(id="sale_3004", customer_id="cus_1003", product_id="prd_2002", quantity=4, sold_at=date(2026, 2, 17)),
    Sale(id="sale_3005", customer_id="cus_1005", product_id="prd_2005", quantity=7, sold_at=date(2026, 3, 2)),
    Sale(id="sale_3006", customer_id="cus_1001", product_id="prd_2003", quantity=2, sold_at=date(2026, 3, 19)),
    Sale(id="sale_3007", customer_id="cus_1004", product_id="prd_2001", quantity=5, sold_at=date(2026, 4, 8)),
    Sale(id="sale_3008", customer_id="cus_1002", product_id="prd_2002", quantity=10, sold_at=date(2026, 4, 26)),
    Sale(id="sale_3009", customer_id="cus_1005", product_id="prd_2004", quantity=9, sold_at=date(2026, 5, 7)),
    Sale(id="sale_3010", customer_id="cus_1003", product_id="prd_2005", quantity=3, sold_at=date(2026, 5, 20)),
    Sale(id="sale_3011", customer_id="cus_1001", product_id="prd_2004", quantity=14, sold_at=date(2026, 6, 1)),
    Sale(id="sale_3012", customer_id="cus_1004", product_id="prd_2002", quantity=8, sold_at=date(2026, 6, 6)),
    Sale(id="sale_3013", customer_id="cus_1006", product_id="prd_2006", quantity=5, sold_at=date(2026, 6, 12)),
    Sale(id="sale_3014", customer_id="cus_1007", product_id="prd_2003", quantity=4, sold_at=date(2026, 6, 18)),
    Sale(id="sale_3015", customer_id="cus_1008", product_id="prd_2001", quantity=3, sold_at=date(2026, 7, 3)),
    Sale(id="sale_3016", customer_id="cus_1007", product_id="prd_2006", quantity=9, sold_at=date(2026, 7, 15)),
    Sale(id="sale_3017", customer_id="cus_1002", product_id="prd_2005", quantity=4, sold_at=date(2026, 8, 2)),
    Sale(id="sale_3018", customer_id="cus_1008", product_id="prd_2002", quantity=11, sold_at=date(2026, 8, 18)),
]


def seed_database() -> None:
    init_db()
    with SessionLocal() as session:
        session.query(Sale).delete()
        session.query(Product).delete()
        session.query(Customer).delete()
        session.add_all(CUSTOMERS)
        session.add_all(PRODUCTS)
        session.add_all(SALES)
        session.commit()


if __name__ == "__main__":
    seed_database()
    print("Seeded SQLite database with customers, products, and sales.")
