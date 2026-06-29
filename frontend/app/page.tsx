import { fetchHealth } from "@/lib/api";

export default async function HomePage() {
  const health = await fetchHealth();

  return (
    <main className="flex min-h-screen flex-col items-center justify-center gap-6 p-8">
      <div className="text-center">
        <h1 className="text-4xl font-bold tracking-tight">CareerKundi</h1>
        <p className="mt-2 text-lg text-slate-600">
          Next-generation agentic AI career platform
        </p>
      </div>

      <div className="rounded-lg border border-slate-200 bg-white px-6 py-4 shadow-sm">
        <p className="text-sm font-medium text-slate-500">API status</p>
        <p className="mt-1 text-base">
          {health ? (
            <span className="text-green-600">Connected</span>
          ) : (
            <span className="text-amber-600">Backend unavailable</span>
          )}
        </p>
      </div>
    </main>
  );
}
