/**
 * Demo Mode Configuration
 * 
 * When DEMO_MODE is true:
 * - All API calls are intercepted and return mock data
 * - Broken features show fallback UI instead of errors
 * - No actual backend requests are made
 * - Demo can run even if backend is offline
 */

export const DEMO_MODE = true;

// Demo data for fallback rendering
export const DEMO_DATA = {
  projects: [
    {
      id: "proj-1",
      name: "AI Assistant Service",
      path: "/home/user/projects/ai-assistant",
      created_at: "2025-12-01",
      status: "active",
    },
    {
      id: "proj-2",
      name: "Web Frontend",
      path: "/home/user/projects/web-frontend",
      created_at: "2025-11-15",
      status: "active",
    },
  ],
  workflows: [
    {
      id: "wf-1",
      name: "Code Analysis Run",
      status: "completed",
      created_at: "2026-01-10T14:23:00Z",
      duration: "2.45s",
      files_changed: 12,
    },
    {
      id: "wf-2",
      name: "Generation Run",
      status: "completed",
      created_at: "2026-01-08T09:15:00Z",
      duration: "5.12s",
      files_changed: 28,
    },
  ],
  repositorySummaries: [
    {
      name: "auth-service",
      files: 45,
      lines_of_code: 3200,
      languages: ["Python", "TypeScript"],
      last_modified: "2025-12-20",
    },
  ],
  models: [
    { id: "gpt-4", name: "GPT-4", role: "supervisor", available: true },
    { id: "gpt-3.5", name: "GPT-3.5 Turbo", role: "coder", available: true },
    { id: "claude", name: "Claude 3", role: "reviewer", available: false },
  ],
  metrics: {
    total_runs: 156,
    avg_duration: 3.2,
    avg_files_changed: 18.5,
    validation_ok_rate: 0.89,
  },
  logs: [
    {
      id: "log-1",
      ts: Date.now() / 1000 - 300,
      level: "INFO",
      event: "Workflow started",
    },
    {
      id: "log-2",
      ts: Date.now() / 1000 - 120,
      level: "INFO",
      event: "Code analysis completed",
    },
    {
      id: "log-3",
      ts: Date.now() / 1000 - 60,
      level: "INFO",
      event: "Generation complete",
    },
  ],
};

/**
 * Safe API wrapper
 * Returns demo data when DEMO_MODE is true
 * Prevents crashes from actual API failures
 */
export async function safeFetch<T>(
  url: string,
  endpoint: keyof typeof DEMO_DATA,
  opts?: RequestInit
): Promise<T | null> {
  if (!DEMO_MODE) {
    // In production mode, make actual request
    try {
      const res = await fetch(url, opts);
      if (!res.ok) return null;
      return res.json();
    } catch {
      return null;
    }
  }

  // In demo mode, return mock data
  return (DEMO_DATA[endpoint] || null) as T;
}
