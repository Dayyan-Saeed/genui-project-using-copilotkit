import {
  CopilotRuntime,
  ExperimentalEmptyAdapter,
  copilotRuntimeNextJSAppRouterEndpoint
} from "@copilotkit/runtime";
import { BuiltInAgent, defineTool } from "@copilotkit/runtime/v2";
import { NextRequest } from "next/server";
import { z } from "zod";

const queryBusinessDatabase = defineTool({
  name: "query_business_database",
  description:
    "Query the Python AI backend. It uses LangGraph/LangChain to join customer/product/sales records, plan the analysis, and return GenUI-ready dashboard data.",
  parameters: z.object({
    query: z.string().describe("The user's natural language analytics question."),
    customerId: z.string().optional().describe("Optional customer id filter, such as cus_1001."),
    productId: z.string().optional().describe("Optional product id filter, such as prd_2001."),
    region: z.enum(["North", "South", "East", "West"]).optional(),
    segment: z.enum(["Enterprise", "Mid-Market", "SMB"]).optional()
  }),
  execute: async (filters) => {
    const pythonApiUrl = process.env.PYTHON_AI_API_URL ?? "http://127.0.0.1:8000";
    const response = await fetch(`${pythonApiUrl}/analyze-sales`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify(filters)
    });

    if (!response.ok) {
      throw new Error(`Python AI backend returned ${response.status}: ${await response.text()}`);
    }

    return response.json();
  }
});

const runtime = new CopilotRuntime({
  agents: {
    default: new BuiltInAgent({
      model: "google:gemini-2.5-flash",
      apiKey: process.env.GOOGLE_GENERATIVE_AI_API_KEY ?? process.env.GOOGLE_API_KEY,
      maxSteps: 6,
      tools: [queryBusinessDatabase],
      prompt: `
You are a concise revenue analyst embedded in a CopilotKit generative UI app.

The database has three tables:
- customers: id, name, segment, region
- products: id, name, category, price
- sales: id, customerId, productId, quantity, soldAt

Important workflow:
1. For any analytics question, call query_business_database first and pass the user's request as the query parameter.
2. The tool calls a Python FastAPI service that uses LangGraph/LangChain and returns dashboard JSON.
3. Explain the answer briefly.
4. When the user asks to see, display, chart, compare, summarize, or visualize sales/customer/product data, call the frontend tool render_sales_dashboard using the dashboard object returned by query_business_database.
5. Use dollars for revenue and keep labels human readable.
`
    })
  }
});

const serviceAdapter = new ExperimentalEmptyAdapter();

export const POST = async (req: NextRequest) => {
  const { handleRequest } = copilotRuntimeNextJSAppRouterEndpoint({
    runtime,
    serviceAdapter,
    endpoint: "/api/copilotkit"
  });

  return handleRequest(req);
};
