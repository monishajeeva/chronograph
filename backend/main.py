from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="ChronoGraph API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    question: str
    conversation_id: str | None = None


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/chat-sample")
def chat(req: ChatRequest):
    return {
        "conversation_id": "c1",
        "answer": "Sales dropped 18% in March 2024. A price increase on Rice 5kg and a supplier delay caused stock-outs [S1][S2].",
        "timeline": [
            {
                "date": "2024-02-20",
                "title": "Price increase on Rice 5kg",
                "type": "price_change",
                "description": "Price raised from 280 to 320.",
                "source_ids": ["S1"],
            },
            {
                "date": "2024-03-05",
                "title": "Supplier delay",
                "type": "supplier_delay",
                "description": "Shipment from Supplier A arrived 10 days late.",
                "source_ids": ["S2"],
            },
        ],
        "graph": {
            "nodes": [
                {"id": "n1", "label": "Rice 5kg", "type": "product"},
                {"id": "n2", "label": "Price increase", "type": "event"},
                {"id": "n3", "label": "Supplier A", "type": "supplier"},
            ],
            "edges": [
                {"id": "e1", "source": "n2", "target": "n1", "relation": "AFFECTED", "date": "2024-02-20"},
                {"id": "e2", "source": "n3", "target": "n1", "relation": "SUPPLIES", "date": "2024-03-05"},
            ],
        },
        "sources": [
            {
                "id": "S1",
                "type": "event",
                "title": "Price change record",
                "date": "2024-02-20",
                "snippet": "Rice 5kg price updated from 280 to 320.",
                "file": "events.csv",
                "row": 12,
            },
            {
                "id": "S2",
                "type": "event",
                "title": "Supplier delay record",
                "date": "2024-03-05",
                "snippet": "Supplier A shipment delayed by 10 days.",
                "file": "events.csv",
                "row": 27,
            },
        ],
    }
    from pathlib import Path

import pandas as pd
from fastapi import Query

DATA_DIR = Path(__file__).parent / "data"


@app.get("/api/analytics")
def analytics(
    from_month: str | None = Query(None, alias="from"),
    to_month: str | None = Query(None, alias="to"),
):
    sales = pd.read_csv(DATA_DIR / "sales.csv")
    if from_month:
        sales = sales[sales["month"] >= from_month]
    if to_month:
        sales = sales[sales["month"] <= to_month]

    monthly = (
        sales.groupby("month")
        .agg(total_sales=("revenue", "sum"), units=("units_sold", "sum"))
        .reset_index()
    )
    top = (
        sales.groupby("product")["revenue"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )
    return {
        "monthly_sales": [
            {"month": r.month, "total_sales": int(r.total_sales), "units": int(r.units)}
            for r in monthly.itertuples()
        ],
        "top_products": [
            {"name": r.product, "sales": int(r.revenue)} for r in top.itertuples()
        ],
    }
@app.get("/api/events")
def events(
    type: str | None = None,
    product: str | None = None,
    from_date: str | None = Query(None, alias="from"),
    to_date: str | None = Query(None, alias="to"),
):
    df = pd.read_csv(DATA_DIR / "events.csv").fillna("")
    if type:
        df = df[df["type"] == type]
    if product:
        df = df[df["product"] == product]
    if from_date:
        df = df[df["date"] >= from_date]
    if to_date:
        df = df[df["date"] <= to_date]
    return {"events": df.to_dict(orient="records")}


@app.get("/api/sources")
def sources():
    df = pd.read_csv(DATA_DIR / "events.csv").fillna("")
    return {
        "sources": [
            {
                "id": f"S{r.id}",
                "type": "event",
                "title": r.title,
                "date": r.date,
                "snippet": r.description,
                "file": "events.csv",
                "row": int(r.id) + 1,
            }
            for r in df.itertuples()
        ]
    }
@app.get("/api/graph")
def graph(
    product: str | None = None,
    from_date: str | None = Query(None, alias="from"),
    to_date: str | None = Query(None, alias="to"),
):
    df = pd.read_csv(DATA_DIR / "events.csv").fillna("")
    if product:
        df = df[df["product"] == product]
    if from_date:
        df = df[df["date"] >= from_date]
    if to_date:
        df = df[df["date"] <= to_date]

    nodes = {}
    edges = []

    for r in df.itertuples():
        event_id = f"event_{r.id}"
        nodes[event_id] = {
            "id": event_id,
            "label": r.title,
            "type": "event",
            "event_type": r.type,
            "date": r.date,
        }
        if r.product:
            product_id = "product_" + r.product.replace(" ", "_")
            nodes[product_id] = {"id": product_id, "label": r.product, "type": "product"}
            edges.append(
                {
                    "id": f"e{r.id}_product",
                    "source": event_id,
                    "target": product_id,
                    "relation": "AFFECTED",
                    "date": r.date,
                }
            )
            if r.supplier:
                supplier_id = "supplier_" + r.supplier.replace(" ", "_")
                nodes[supplier_id] = {"id": supplier_id, "label": r.supplier, "type": "supplier"}
                edges.append(
                    {
                        "id": f"e{r.id}_supplier",
                        "source": supplier_id,
                        "target": product_id,
                        "relation": "SUPPLIES",
                        "date": r.date,
                    }
                )

    return {"nodes": list(nodes.values()), "edges": edges}
@app.get("/api/explain")
def explain(month: str = "2026-03"):
    sales = pd.read_csv(DATA_DIR / "sales.csv")
    events_df = pd.read_csv(DATA_DIR / "events.csv").fillna("")

    months = sorted(sales["month"].unique())
    if month not in months or months.index(month) == 0:
        return {"error": "Choose a month that has a previous month in the data."}
    prev = months[months.index(month) - 1]

    prev_total = int(sales[sales["month"] == prev]["revenue"].sum())
    this_total = int(sales[sales["month"] == month]["revenue"].sum())
    change = round((this_total - prev_total) / prev_total * 100, 1)

    product_changes = []
    for name in sales["product"].unique():
        a = sales[(sales["month"] == prev) & (sales["product"] == name)]["revenue"].sum()
        b = sales[(sales["month"] == month) & (sales["product"] == name)]["revenue"].sum()
        product_changes.append((name, int(b - a)))
    product_changes.sort(key=lambda x: x[1])
    product, product_change = product_changes[0]

    direction = "dropped" if change < 0 else "rose"
    answer = (
        f"Sales {direction} {abs(change)}% in {month} compared with {prev} "
        f"({prev_total} to {this_total})."
    )

    timeline = []
    sources = []
    if product_change < 0:
        related = events_df[
            (events_df["product"] == product)
            & (events_df["date"] >= f"{prev}-15")
            & (events_df["date"] <= f"{month}-31")
        ]
        for r in related.itertuples():
            timeline.append(
                {
                    "date": r.date,
                    "title": r.title,
                    "type": r.type,
                    "description": r.description,
                    "source_ids": [f"S{r.id}"],
                }
            )
            sources.append(
                {
                    "id": f"S{r.id}",
                    "type": "event",
                    "title": r.title,
                    "date": r.date,
                    "snippet": r.description,
                    "file": "events.csv",
                    "row": int(r.id) + 1,
                }
            )
        answer += f" The biggest drop was {product} ({product_change})."
        if sources:
            cites = "".join(f"[{s['id']}]" for s in sources)
            answer += f" Related events: {cites}."

    return {
        "month": month,
        "answer": answer,
        "timeline": timeline,
        "sources": sources,
    }

    MONTHS = {
    "january": "2026-01",
    "february": "2026-02",
    "march": "2026-03",
    "april": "2026-04",
    "may": "2026-05",
}


@app.post("/api/chat")
def chat_real(req: ChatRequest):
    q = req.question.lower()
    month = "2026-03"
    for name, value in MONTHS.items():
        if name in q:
            month = value

    result = explain(month)
    if "error" in result:
        return {
            "conversation_id": req.conversation_id or "c1",
            "answer": result["error"],
            "timeline": [],
            "graph": {"nodes": [], "edges": []},
            "sources": [],
        }

    dates = [t["date"] for t in result["timeline"]]
    g = graph(
        product=None,
        from_date=min(dates) if dates else None,
        to_date=max(dates) if dates else None,
    )
    return {
        "conversation_id": req.conversation_id or "c1",
        "answer": result["answer"],
        "timeline": result["timeline"],
        "graph": g,
        "sources": result["sources"],
    }

MONTHS = {
    "january": "2026-01",
    "february": "2026-02",
    "march": "2026-03",
    "april": "2026-04",
    "may": "2026-05",
}
@app.get("/api/summary")
def summary():
    sales = pd.read_csv(DATA_DIR / "sales.csv")
    events_df = pd.read_csv(DATA_DIR / "events.csv").fillna("")

    months = sorted(sales["month"].unique())
    latest = months[-1]
    prev = months[-2]

    latest_rev = int(sales[sales["month"] == latest]["revenue"].sum())
    prev_rev = int(sales[sales["month"] == prev]["revenue"].sum())
    change = round((latest_rev - prev_rev) / prev_rev * 100, 1)

    return {
        "total_revenue": int(sales["revenue"].sum()),
        "total_units": int(sales["units_sold"].sum()),
        "active_products": int(sales["product"].nunique()),
        "inventory_alerts": int((events_df["type"] == "stock_out").sum()),
        "latest_month": latest,
        "latest_month_revenue": latest_rev,
        "change_vs_previous_month": change,
    }
@app.get("/api/products")
def products():
    sales = pd.read_csv(DATA_DIR / "sales.csv")
    events_df = pd.read_csv(DATA_DIR / "events.csv").fillna("")

    result = []
    for name, group in sales.groupby("product"):
        by_month = group.sort_values("month")
        best = by_month.loc[by_month["revenue"].idxmax()]
        worst = by_month.loc[by_month["revenue"].idxmin()]
        result.append(
            {
                "name": name,
                "total_revenue": int(group["revenue"].sum()),
                "total_units": int(group["units_sold"].sum()),
                "best_month": best["month"],
                "lowest_month": worst["month"],
                "event_count": int((events_df["product"] == name).sum()),
            }
        )
    result.sort(key=lambda x: x["total_revenue"], reverse=True)
    return {"products": result}
@app.get("/api/timeline")
def timeline():
    import csv
    from pathlib import Path

    path = Path(__file__).parent / "data" / "events.csv"
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    if not rows:
        return {"timeline": []}

    date_col = next(c for c in rows[0] if "date" in c.lower())
    months = {}
    for row in sorted(rows, key=lambda r: r[date_col]):
        months.setdefault(row[date_col][:7], []).append(row)

    return {"timeline": [{"month": m, "events": e} for m, e in months.items()]}
@app.get("/api/search")
def search_events(q: str = ""):
    import csv
    from pathlib import Path

    path = Path(__file__).parent / "data" / "events.csv"
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    word = q.strip().lower()
    results = [
        r for r in rows
        if word and word in " ".join(str(v) for v in r.values()).lower()
    ]
    return {"query": q, "count": len(results), "results": results}
@app.get("/api/event-types")
def event_types():
    import csv
    from collections import Counter
    from pathlib import Path

    path = Path(__file__).parent / "data" / "events.csv"
    with open(path, newline="", encoding="utf-8-sig") as f:
        counts = Counter(row["type"] for row in csv.DictReader(f))

    return {"total": sum(counts.values()), "types": dict(counts)}
@app.get("/api/suppliers")
def suppliers():
    import csv
    from pathlib import Path

    path = Path(__file__).parent / "data" / "events.csv"
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    result = {}
    for row in rows:
        name = row["supplier"].strip()
        if name:
            result.setdefault(name, []).append(
                {"date": row["date"], "type": row["type"], "title": row["title"]}
            )

    return {"suppliers": result}