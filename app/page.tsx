import { BusinessAssistant } from "@/components/business-assistant";
import { querySalesDatabase } from "@/lib/mock-database";

export default function Home() {
  const initialData = querySalesDatabase();

  return <BusinessAssistant initialData={initialData} />;
}
