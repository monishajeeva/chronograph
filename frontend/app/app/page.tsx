"use client";

import { useEffect, useState } from "react";
const stats = [
  { title: "Total Revenue", value: "₹12,45,000", change: "+12.5%", icon: "₹" },
  { title: "Total Orders", value: "2,840", change: "+8.2%", icon: "▤" },
  { title: "Active Products", value: "1,256", change: "+4.3%", icon: "□" },
  { title: "Inventory Alerts", value: "18", change: "Needs attention", icon: "!" },
];

const events = [
  { date: "March 24", title: "Product stock-out", detail: "Popular products became unavailable", type: "Inventory" },
  { date: "March 19", title: "Price change", detail: "Prices updated for selected products", type: "Pricing" },
  { date: "March 12", title: "Supplier delay", detail: "A delivery arrived later than expected", type: "Supply" },
  { date: "March 05", title: "Festival promotion", detail: "Special discounts launched", type: "Promotion" },
];

export default function Home() {
const [analytics, setAnalytics] = useState<any>(null);
const [apiEvents, setApiEvents] = useState<any[]>([]);
const [eventsearch, setEventearch] = useState("");
const [activeTab, setActiveTab] = useState("Overview");
useEffect(() => {
  fetch("http://127.0.0.1:8000/api/analytics")
    .then((res) => res.json())
    .then((data) => {
      setAnalytics(data);
      console.log("Analytics Data:", data);
    })
    .catch((error) => console.error(error));
    fetch("http://127.0.0.1:8000/api/events")
  .then((res) => res.json())
  .then((data) => {
    setApiEvents(data.events || []);
    console.log("Events Data:", data);
  })
  .catch((error) => console.error(error));
}, []);
const filteredEvents = apiEvents.filter((event) =>
  JSON.stringify(event)
    .toLowerCase()
    .includes(eventsearch.toLowerCase())
);
  return (
    <main className="min-h-screen bg-slate-50 text-slate-900 md:flex">
      <aside className="w-full bg-slate-950 p-6 text-white md:min-h-screen md:w-64">
        <h1 className="text-2xl font-bold">ChronoGraph<span className="text-cyan-400">.</span></h1>
        <p className="mt-2 text-xs text-slate-400">RETAIL INTELLIGENCE</p>

        <nav className="mt-10 space-y-3">
  {[
    "Overview",
    "Sales Analytics",
    "Historical Timeline",
    "Knowledge Graph",
    "AI Assistant",
    "Sources",
  ].map((item) => (
    <button
      key={item}
      onClick={() => setActiveTab(item)}
      className={`w-full text-left rounded-lg px-4 py-3 font-medium transition ${
        activeTab === item
          ? "bg-cyan-500 text-slate-900"
          : "text-slate-300 hover:bg-slate-800"
      }`}
    >
      {item}
    </button>
  ))}
</nav>

        <div className="mt-12 rounded-xl border border-slate-700 p-4">
          <p className="text-sm font-semibold">ChronoGraph AI</p>
          <p className="mt-2 text-xs text-slate-400">Your historical business intelligence assistant.</p>
          <p className="mt-3 text-xs text-cyan-400">● Demo mode</p>
        </div>
      </aside>

      <section className="min-w-0 flex-1 p-5 md:p-9">

  {activeTab === "Overview" && (
    <>
      <header className="flex flex-wrap items-center justify-between">

          <div>
            <p className="text-sm text-slate-500">Retail / Overview</p>
            <h2 className="mt-1 text-3xl font-bold">Business Overview</h2>
            <p className="mt-2 text-sm text-slate-500">Understand your business through historical data.</p>
          </div>
          <div className="rounded-lg border bg-white px-4 py-3 text-sm">📅 March 2026</div>
        </header>

        <div className="mt-8 grid gap-5 sm:grid-cols-2 xl:grid-cols-4">
          {stats.map((item) => (
            <div key={item.title} className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
              <div className="flex items-center justify-between">
                <p className="text-sm text-slate-500">{item.title}</p>
                <span className="rounded-lg bg-cyan-50 px-3 py-2 font-bold text-cyan-700">{item.icon}</span>
              </div>
              <h3 className="mt-5 text-2xl font-bold">
  {item.title === "Total Revenue"
    ? `₹${(analytics?.monthly_sales?.reduce((sum: number, m: any) => sum + m.total_sales, 0) ?? 0).toLocaleString("en-IN")}`
    : item.title === "Total Orders"
    ? (analytics?.monthly_sales?.reduce((sum: number, m: any) => sum + m.units, 0) ?? 0).toLocaleString("en-IN")
    : item.value}
</h3>
              <p className="mt-2 text-xs text-slate-500">{item.change}</p>
            </div>
          ))}
        </div>

        <div className="mt-8 grid gap-6 xl:grid-cols-3">
          <div className="rounded-2xl border bg-white p-6 shadow-sm xl:col-span-2">
            <h3 className="text-lg font-bold">Sales Performance</h3>
            <p className="mt-1 text-sm text-slate-500">Illustrative monthly revenue data</p>
            <div className="mt-8 flex h-52 items-end justify-around gap-3 border-b border-slate-200 px-2">
              {(analytics?.monthly_sales || []).map((item: any, i: number) => {
  const maxSales = Math.max(
    ...(analytics?.monthly_sales || []).map((x: any) => x.total_sales),
    1
  );

  const height = (item.total_sales / maxSales) * 100;

  return (
    <div key={i} className="flex h-full flex-1 items-end">
      <div
        className="w-full rounded-t-md bg-cyan-500 hover:bg-cyan-700"
        style={{ height: `${height}%` }}
        title={`${item.month}: ₹${item.total_sales.toLocaleString("en-IN")}`}
      />
    </div>
  );
})}
            </div>
            <div className="mt-3 flex justify-between text-xs text-slate-400">
              <span>Jan</span><span>Feb</span><span>Mar</span><span>Apr</span>
              <span>May</span><span>Jun</span>
            </div>
          </div>

          <div className="rounded-2xl border bg-white p-6 shadow-sm">
            <h3 className="text-lg font-bold">AI Business Insight</h3>
            <p className="mt-2 text-sm text-slate-500">Explore historical business performance.</p>
            <div className="mt-6 rounded-xl bg-slate-50 p-4">
              <p className="text-sm font-medium">Try asking:</p>
              <p className="mt-3 text-sm text-slate-600">Why did sales decrease in March?</p>
            </div>
            <button className="mt-5 w-full rounded-lg bg-slate-950 px-4 py-3 text-sm font-semibold text-white">
              Open AI Assistant →
            </button>
          </div>
        </div>

        <div className="mt-8 rounded-2xl border bg-white p-6 shadow-sm">
  <h3 className="text-lg font-bold">Top Products</h3>
  <p className="mt-1 text-sm text-slate-500">
    Best-selling products by revenue
  </p>

  <div className="mt-5 space-y-4">
    {(analytics?.top_products || []).map((product: any, i: number) => (
      <div
        key={product.name}
        className="flex items-center justify-between rounded-lg bg-slate-50 p-4"
      >
        <div className="flex items-center gap-3">
          <span className="font-bold text-cyan-600">{i + 1}.</span>
          <span className="font-medium">{product.name}</span>
        </div>

        <span className="font-bold text-slate-800">
          ₹{product.sales.toLocaleString("en-IN")}
        </span>
      </div>
    ))}
  </div>
</div>
        <div className="mt-8 rounded-2xl border bg-white p-6 shadow-sm">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h3 className="text-lg font-bold">Historical Business Events</h3>
              <p className="mt-1 text-sm text-slate-500">Important events from the business timeline</p>
            </div>
            <span className="rounded-full bg-cyan-50 px-3 py-2 text-xs font-medium text-cyan-700">Sample data</span>
          </div>
<div className="mb-4">
  <input
    type="text"
    placeholder="Search events or products..."
    value={eventsearch}
    onChange={(e) => setEventearch(e.target.value)}
    className="w-full rounded-lg border border-slate-300 bg-white p-3 text-sm outline-none focus:border-cyan-500"
  />
  <p className="mt-2 text-sm text-slate-500">
    Showing {filteredEvents.length} events
  </p>
</div>
          <div className="mt-6 space-y-5">
            {filteredEvents.map((event) => (
  <div key={event.title} className="flex gap-4 rounded-lg border border-slate-200 bg-white p-4 shadow-sm transition hover:shadow-md">
    <div className="mt-1 h-3 w-3 shrink-0 rounded-full bg-cyan-500" />
                <div className="flex-1">
                  <div className="flex flex-wrap justify-between gap-2">
                    <h4 className="font-semibold">{event.title}</h4>
                    <span className="text-xs text-slate-400">{event.date}</span>
                  </div>
                  <p className="mt-1 text-sm text-slate-500">{event.detail}</p>
                  <span className="mt-2 inline-block rounded bg-slate-100 px-2 py-1 text-xs text-slate-600">{event.type}</span>
                </div>
              </div>
            ))}
          {apiEvents.length === 0 && (
  <p className="text-sm text-slate-500 text-center py-4">
    No historical business events available.
  </p>
)}
          </div>
    </div>

    </>
    )}

    <footer className="mt-8 text-center text-xs text-slate-400">
      ChronoGraph © 2026 · AI-Powered Retail Historical Intelligence
    </footer>
</section>
    </main>
  );
}
