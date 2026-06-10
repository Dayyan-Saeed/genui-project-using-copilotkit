"use client";

import { CopilotChat, CopilotKitProvider, useComponent } from "@copilotkit/react-core/v2";
import { z } from "zod";
import { SalesDashboard, salesDashboardSchema } from "@/components/sales-dashboard";
import type { querySalesDatabase } from "@/lib/mock-database";

type SalesSnapshot = ReturnType<typeof querySalesDatabase>;

const samplePrompts = [
  "Show total revenue by region",
  "Which customers bought the most?",
  "Compare product revenue",
  "Show Enterprise segment sales"
];

export function BusinessAssistant({ initialData }: { initialData: SalesSnapshot }) {
  return (
    <CopilotKitProvider runtimeUrl="/api/copilotkit" useSingleEndpoint>
      <AssistantWorkspace initialData={initialData} />
    </CopilotKitProvider>
  );
}

function AssistantWorkspace({ initialData }: { initialData: SalesSnapshot }) {
  useComponent(
    {
      name: "render_sales_dashboard",
      description:
        "Render a sales analytics dashboard from joined customer, product, and sales data. Use this after querying the database.",
      parameters: salesDashboardSchema,
      render: SalesDashboard
    }
  );

  return (
    <main className="app-shell">
      <section className="workspace">
        <div className="dashboard-panel">
          <div className="workspace-header">
            <div>
              <p className="eyebrow">CopilotKit + Gemini</p>
              <h1>Sales GenUI Assistant</h1>
            </div>
            <div className="status-pill">Mock DB connected</div>
          </div>

          <SalesDashboard
            title="Current sales snapshot"
            summary="The local dataset joins sales IDs to customers and products before calculating revenue."
            totals={initialData.totals}
            chart={initialData.revenueByProduct.map((item) => ({
              label: item.label,
              value: item.revenue
            }))}
            rows={initialData.rows.slice(0, 8).map((sale) => ({
              id: sale.id,
              date: sale.soldAt,
              customer: sale.customerName,
              product: sale.productName,
              region: sale.customerRegion,
              quantity: sale.quantity,
              revenue: sale.revenue
            }))}
          />
        </div>

        <aside className="chat-panel">
          <div className="prompt-strip" aria-label="Example prompts">
            {samplePrompts.map((prompt) => (
              <span key={prompt}>{prompt}</span>
            ))}
          </div>
          <CopilotChat
            agentId="default"
            labels={{
              modalHeaderTitle: "Revenue analyst",
              chatInputPlaceholder: "Ask about revenue, customers, products, regions...",
              welcomeMessageText:
                "Ask me to analyze customers, products, sales, regions, or segments. I can query the database and render a dashboard."
            }}
          />
        </aside>
      </section>
    </main>
  );
}

export const _schemaCheck: z.ZodTypeAny = salesDashboardSchema;
