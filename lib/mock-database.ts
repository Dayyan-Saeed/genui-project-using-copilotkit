export type Customer = {
  id: string;
  name: string;
  segment: "Enterprise" | "Mid-Market" | "SMB";
  region: "North" | "South" | "East" | "West";
};

export type Product = {
  id: string;
  name: string;
  category: "Hardware" | "Software" | "Services";
  price: number;
};

export type Sale = {
  id: string;
  customerId: string;
  productId: string;
  quantity: number;
  soldAt: string;
};

export type JoinedSale = Sale & {
  customerName: string;
  customerSegment: Customer["segment"];
  customerRegion: Customer["region"];
  productName: string;
  productCategory: Product["category"];
  unitPrice: number;
  revenue: number;
};

export const customers: Customer[] = [
  { id: "cus_1001", name: "Northstar Health", segment: "Enterprise", region: "North" },
  { id: "cus_1002", name: "Brightline Retail", segment: "Mid-Market", region: "East" },
  { id: "cus_1003", name: "Civic Labs", segment: "SMB", region: "West" },
  { id: "cus_1004", name: "Atlas Manufacturing", segment: "Enterprise", region: "South" },
  { id: "cus_1005", name: "Juniper Finance", segment: "Mid-Market", region: "North" }
];

export const products: Product[] = [
  { id: "prd_2001", name: "Insight Platform", category: "Software", price: 2400 },
  { id: "prd_2002", name: "Edge Gateway", category: "Hardware", price: 850 },
  { id: "prd_2003", name: "Implementation Sprint", category: "Services", price: 5200 },
  { id: "prd_2004", name: "Analytics Add-on", category: "Software", price: 780 },
  { id: "prd_2005", name: "Support Retainer", category: "Services", price: 1600 }
];

export const sales: Sale[] = [
  { id: "sale_3001", customerId: "cus_1001", productId: "prd_2001", quantity: 6, soldAt: "2026-01-11" },
  { id: "sale_3002", customerId: "cus_1002", productId: "prd_2004", quantity: 12, soldAt: "2026-01-22" },
  { id: "sale_3003", customerId: "cus_1004", productId: "prd_2003", quantity: 3, soldAt: "2026-02-04" },
  { id: "sale_3004", customerId: "cus_1003", productId: "prd_2002", quantity: 4, soldAt: "2026-02-17" },
  { id: "sale_3005", customerId: "cus_1005", productId: "prd_2005", quantity: 7, soldAt: "2026-03-02" },
  { id: "sale_3006", customerId: "cus_1001", productId: "prd_2003", quantity: 2, soldAt: "2026-03-19" },
  { id: "sale_3007", customerId: "cus_1004", productId: "prd_2001", quantity: 5, soldAt: "2026-04-08" },
  { id: "sale_3008", customerId: "cus_1002", productId: "prd_2002", quantity: 10, soldAt: "2026-04-26" },
  { id: "sale_3009", customerId: "cus_1005", productId: "prd_2004", quantity: 9, soldAt: "2026-05-07" },
  { id: "sale_3010", customerId: "cus_1003", productId: "prd_2005", quantity: 3, soldAt: "2026-05-20" },
  { id: "sale_3011", customerId: "cus_1001", productId: "prd_2004", quantity: 14, soldAt: "2026-06-01" },
  { id: "sale_3012", customerId: "cus_1004", productId: "prd_2002", quantity: 8, soldAt: "2026-06-06" }
];

export function getJoinedSales(): JoinedSale[] {
  return sales.map((sale) => {
    const customer = customers.find((item) => item.id === sale.customerId);
    const product = products.find((item) => item.id === sale.productId);

    if (!customer || !product) {
      throw new Error(`Missing lookup record for sale ${sale.id}`);
    }

    return {
      ...sale,
      customerName: customer.name,
      customerSegment: customer.segment,
      customerRegion: customer.region,
      productName: product.name,
      productCategory: product.category,
      unitPrice: product.price,
      revenue: product.price * sale.quantity
    };
  });
}

function sumRevenue(rows: JoinedSale[]) {
  return rows.reduce((total, sale) => total + sale.revenue, 0);
}

function groupRevenue(rows: JoinedSale[], key: keyof JoinedSale) {
  const totals = new Map<string, number>();

  for (const row of rows) {
    const group = String(row[key]);
    totals.set(group, (totals.get(group) ?? 0) + row.revenue);
  }

  return Array.from(totals, ([label, revenue]) => ({ label, revenue })).sort(
    (a, b) => b.revenue - a.revenue
  );
}

export function querySalesDatabase(filters?: {
  customerId?: string;
  productId?: string;
  region?: Customer["region"];
  segment?: Customer["segment"];
}) {
  const rows = getJoinedSales().filter((sale) => {
    return (
      (!filters?.customerId || sale.customerId === filters.customerId) &&
      (!filters?.productId || sale.productId === filters.productId) &&
      (!filters?.region || sale.customerRegion === filters.region) &&
      (!filters?.segment || sale.customerSegment === filters.segment)
    );
  });

  return {
    generatedAt: new Date().toISOString(),
    totals: {
      customers: customers.length,
      products: products.length,
      sales: rows.length,
      revenue: sumRevenue(rows),
      units: rows.reduce((total, sale) => total + sale.quantity, 0)
    },
    topCustomers: groupRevenue(rows, "customerName").slice(0, 5),
    revenueByProduct: groupRevenue(rows, "productName"),
    revenueByRegion: groupRevenue(rows, "customerRegion"),
    rows: rows.sort((a, b) => b.soldAt.localeCompare(a.soldAt))
  };
}
