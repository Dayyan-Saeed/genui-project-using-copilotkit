import { z } from "zod";

export const salesDashboardSchema = z.object({
  title: z.string().describe("Short title for the dashboard."),
  summary: z.string().describe("One sentence summary of the analysis."),
  totals: z.object({
    customers: z.number(),
    products: z.number(),
    sales: z.number(),
    revenue: z.number(),
    units: z.number()
  }),
  chart: z
    .array(
      z.object({
        label: z.string(),
        value: z.number()
      })
    )
    .describe("Revenue chart data. Values should be revenue numbers."),
  rows: z.array(
    z.object({
      id: z.string(),
      date: z.string(),
      customer: z.string(),
      product: z.string(),
      region: z.string(),
      quantity: z.number(),
      revenue: z.number()
    })
  )
});

type SalesDashboardProps = z.infer<typeof salesDashboardSchema>;

const currency = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
  maximumFractionDigits: 0
});

export function SalesDashboard({ title, summary, totals, chart, rows }: SalesDashboardProps) {
  const maxValue = Math.max(...chart.map((item) => item.value), 1);

  return (
    <article className="sales-dashboard">
      <div className="dashboard-title">
        <div>
          <h2>{title}</h2>
          <p>{summary}</p>
        </div>
        <strong>{currency.format(totals.revenue)}</strong>
      </div>

      <div className="metric-grid">
        <Metric label="Customers" value={totals.customers.toString()} />
        <Metric label="Products" value={totals.products.toString()} />
        <Metric label="Sales" value={totals.sales.toString()} />
        <Metric label="Units" value={totals.units.toString()} />
      </div>

      <div className="bar-chart" aria-label="Revenue chart">
        {chart.slice(0, 6).map((item) => (
          <div className="bar-row" key={item.label}>
            <span>{item.label}</span>
            <div className="bar-track">
              <div className="bar-fill" style={{ width: `${Math.max((item.value / maxValue) * 100, 4)}%` }} />
            </div>
            <strong>{currency.format(item.value)}</strong>
          </div>
        ))}
      </div>

      <div className="table-shell">
        <table>
          <thead>
            <tr>
              <th>Date</th>
              <th>Customer</th>
              <th>Product</th>
              <th>Region</th>
              <th>Qty</th>
              <th>Revenue</th>
            </tr>
          </thead>
          <tbody>
            {rows.slice(0, 8).map((row) => (
              <tr key={row.id}>
                <td>{row.date}</td>
                <td>{row.customer}</td>
                <td>{row.product}</td>
                <td>{row.region}</td>
                <td>{row.quantity}</td>
                <td>{currency.format(row.revenue)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </article>
  );
}

function Metric({ label, value }: { label: string; value: string }) {
  return (
    <div className="metric">
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}
