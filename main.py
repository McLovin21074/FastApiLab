from fastapi import FastAPI, HTTPException
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
import psycopg #s
from psycopg.rows import dict_row
from pydantic import BaseModel
from datetime import datetime
from random import randint
class Spare(BaseModel):
    spare_name: str
    spare_description: str | None = None
    spare_type: str
    spare_status: str
    price: int
    quantity: int
    source_updated_at: datetime
    price_raw: str
    source_updated_at_raw: str

app = FastAPI()

def get_conn():
    return psycopg.connect(
        host="localhost",
        dbname="testDB",
        user="postgres",
        password="1234",
        port=5432,
        row_factory=dict_row,  
    )

@app.get("/spares")
def get_all_spares():
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM public.spares_current ORDER BY id")
            rows = cur.fetchall()
    return JSONResponse(content=jsonable_encoder(rows))

@app.get("/spares/{spare_id}")
def get_spare_by_id(spare_id: int):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM public.spares_current WHERE id = %s", (spare_id,))
            row = cur.fetchone()

    if not row:
        raise HTTPException(status_code=404, detail="Not found")

    return JSONResponse(content=jsonable_encoder(row))

@app.post("/spares")
def create_spare(spare: Spare):
    code =  randint(1000,100000)
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO public.spares_current
                (spare_name, spare_description, spare_type, spare_status, price, quantity, source_updated_at, price_raw, source_updated_at_raw)
                VALUES ( %s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING *
                """,
                (
                    spare.spare_name,
                    spare.spare_description,
                    spare.spare_type,
                    spare.spare_status,
                    spare.price,
                    spare.quantity,
                    spare.source_updated_at,
                    spare.price_raw,
                    spare.source_updated_at_raw
                ),
            )
            row = cur.fetchone()

    return JSONResponse(content=jsonable_encoder(row))