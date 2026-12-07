import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import psycopg

DSN = os.environ["PG_DSN"]

app = FastAPI()
app.add_middleware(CORSMiddleware,
                   allow_origins=["http://localhost:5173"],  # alamat dApp Vite di laptop
                   allow_methods=["GET"])

@app.get("/riwayat/{alamat}")
def riwayat(alamat: str, limit: int = 50):
    a = alamat.lower()  # di database alamat disimpan huruf kecil
    with psycopg.connect(DSN) as db:
        rows = db.execute(
            """SELECT block_number, tx_hash, log_index, dari, ke, jumlah::text
               FROM transfers WHERE dari = %s OR ke = %s
               ORDER BY block_number DESC, log_index DESC LIMIT %s""",
            (a, a, limit)).fetchall()
        sampai = db.execute("SELECT blok_akhir FROM checkpoint WHERE nama='dani'").fetchone()[0]
    return {
        "sampai_blok": sampai,
        "transfers": [
            {"blok": r[0], "tx": r[1], "log_index": r[2], "dari": r[3], "ke": r[4], "jumlah": r[5]}
            for r in rows
        ],
    }
