import os
import json, urllib.request
import psycopg

RPC = "http://localhost:8545"
TOKEN = "0xD2385318480C3e2E9661C2b2439B10Ed2deCEb52"
TOPIC = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
POTONGAN = 1000     # blok per permintaan
KONFIRMASI = 12     # jangan baca blok yang terlalu baru

def rpc(method, params):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    req = urllib.request.Request(RPC, body, {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        res = json.load(r)
    if "error" in res:
        raise RuntimeError(res["error"])
    return res["result"]

def alamat(topic):
    return "0x" + topic[-40:]   # 32 byte → ambil 20 byte terakhir

with psycopg.connect(os.environ["PG_DSN"],
                     autocommit=True) as db:
    terakhir = db.execute("SELECT blok_akhir FROM checkpoint WHERE nama='dani'").fetchone()[0]
    puncak = int(rpc("eth_getBlockByNumber", ["finalized", False])["number"], 16)
    print(f"checkpoint {terakhir}, target {puncak}")

    dari = terakhir + 1
    while dari <= puncak:
        ke = min(dari + POTONGAN - 1, puncak)
        logs = rpc("eth_getLogs", [{"fromBlock": hex(dari), "toBlock": hex(ke),
                                    "address": TOKEN, "topics": [TOPIC]}])
        with db.transaction():   # simpan event + checkpoint sekaligus
            for log in logs:
                db.execute(
                    "INSERT INTO transfers VALUES (%s,%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING",
                    (int(log["blockNumber"], 16), log["transactionHash"], int(log["logIndex"], 16),
                     alamat(log["topics"][1]), alamat(log["topics"][2]), int(log["data"], 16)))
            db.execute("UPDATE checkpoint SET blok_akhir=%s WHERE nama='dani'", (ke,))
        if logs:
            print(f"blok {dari}-{ke}: {len(logs)} event")
        dari = ke + 1
    print("selesai")
