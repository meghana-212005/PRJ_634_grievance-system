import time, statistics
from app.database import db
from app.services.blockchain_services import add_block, verify_chain, chain

TOTAL = 1000
WINDOWS = [(0, 100), (400, 500), (900, 1000)]

lat = []
for i in range(TOTAL):
    s = time.perf_counter()
    add_block(f"bench-{i}", "STATUS_UPDATED", {"status": "In Progress"})
    lat.append((time.perf_counter() - s) * 1000)

print("LEDGER (hash-chain)")
for a, b in WINDOWS:
    w = lat[a:b]
    print(f"  blocks {a+1}-{b}: mean={statistics.mean(w):.1f} ms  p95={sorted(w)[int(0.95*len(w))]:.1f} ms  throughput={1000/statistics.mean(w):.1f} blocks/s")
print("  chain valid:", verify_chain())

base = db["bench_baseline"]
blat = []
for i in range(200):
    s = time.perf_counter()
    base.insert_one({"g": f"bench-{i}", "status": "In Progress"})
    blat.append((time.perf_counter() - s) * 1000)
print("BASELINE (plain database write, no ledger)")
print(f"  mean={statistics.mean(blat):.1f} ms  p95={sorted(blat)[int(0.95*len(blat))]:.1f} ms")

chain.delete_many({"grievance_id": {"$regex": "^bench-"}})
base.drop()
print("cleanup done; chain valid:", verify_chain())
