import os
from pathlib import Path
ROOT = Path(__file__).resolve().parent

from typing import Optional
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, FiniteFloat
from calc.dists import D
from calc import engine
from ai import llm

app = FastAPI()

class Base(BaseModel):
    dist: str
    params: dict[str, FiniteFloat]
class Calc(Base):
    op: str
    x: FiniteFloat = Field(ge=-1e6, le=1e6)
    b: Optional[FiniteFloat] = Field(None, ge=-1e6, le=1e6)
class Sim(Base):
    n: int = Field(ge=10, le=20000)

@app.exception_handler(ValueError)
def bad(_, e): return JSONResponse({"detail": str(e)}, 422)

@app.get("/api/distributions")
def dists(): return [{k: v for k, v in d.items() if k not in ("make", "check")} for d in D.values()]
@app.post("/api/calculate")
def calculate(q: Calc): return engine.compute(q.dist, q.params, q.op, q.x, q.b)
@app.post("/api/simulate")
def sim(q: Sim): return {"samples": engine.simulate(q.dist, q.params, q.n)}
@app.post("/api/ai")
def ai(q: Calc): return llm.generate(engine.compute(q.dist, q.params, q.op, q.x, q.b))

# Di Vercel folder public/ disajikan CDN; mount ini hanya untuk lokal
if not os.getenv("VERCEL"):
    app.mount("/", StaticFiles(directory=ROOT / "public", html=True))
