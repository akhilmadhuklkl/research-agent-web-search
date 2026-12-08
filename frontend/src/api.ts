export type ResearchRunAccepted = {
  run_id: string;
  status: "queued";
  question: string;
};

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

export async function createResearchRun(question: string): Promise<ResearchRunAccepted> {
  const response = await fetch(`${API_BASE_URL}/api/research`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });

  if (!response.ok) {
    throw new Error(`Research request failed with status ${response.status}`);
  }

  return response.json() as Promise<ResearchRunAccepted>;
}
