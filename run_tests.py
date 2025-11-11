import os
import json
import subprocess
import time
import hashlib
from itertools import product

def sha256sum(filename):
    h = hashlib.sha256()
    with open(filename, 'rb') as f:
        while chunk := f.read(8192):
            h.update(chunk)
    return h.hexdigest()

# -------------------------
# PARÂMETROS DE TESTE
# -------------------------
block_sizes = [512, 1024, 2048, 4096]
num_leechers = [1, 2]  # quantidade de peers baixando simultaneamente
file_name = "FileA.bin"

# -------------------------
# Gera arquivo de teste
# -------------------------
if not os.path.exists(file_name):
    with open(file_name, "wb") as f:
        f.write(os.urandom(5 * 1024 * 1024))  # 5 MB
print(f"Arquivo de teste '{file_name}' criado.")

# -------------------------
# Loop de testes
# -------------------------
results = []
for block_size, leechers in product(block_sizes, num_leechers):

    print(f"\n=== Teste: block_size={block_size}, leechers={leechers} ===")

    # Cria peer1 (seeder)
    peer1_cfg = {
        "peer_id": "peer1",
        "ip": "127.0.0.1",
        "port": 5001,
        "neighbors": [{"ip": "127.0.0.1", "port": 5002 + i} for i in range(leechers)],
        "file": file_name,
        "block_size": block_size,
        "mode": "seeder"
    }
    with open("peer1.json", "w") as f:
        json.dump(peer1_cfg, f, indent=4)

    # Cria leechers
    for i in range(leechers):
        peer_cfg = {
            "peer_id": f"peer{i+2}",
            "ip": "127.0.0.1",
            "port": 5002 + i,
            "neighbors": [{"ip": "127.0.0.1", "port": 5001}],
            "file": file_name,
            "block_size": block_size,
            "mode": "leecher"
        }
        with open(f"peer{i+2}.json", "w") as f:
            json.dump(peer_cfg, f, indent=4)

    # Inicia seeder
    seeder = subprocess.Popen(["python", "peer.py", "peer1.json"])
    time.sleep(2)  # dá tempo para o seeder iniciar

    # Inicia leechers
    leechers_procs = []
    start_time = time.time()
    for i in range(leechers):
        proc = subprocess.Popen(["python", "peer.py", f"peer{i+2}.json"])
        leechers_procs.append(proc)

    # Aguarda os leechers terminarem
    for proc in leechers_procs:
        proc.wait()

    total_time = time.time() - start_time
    print(f"Tempo total: {total_time:.2f}s")

    # Verifica integridade (opcional)
    orig_hash = sha256sum(file_name)
    ok = True
    for i in range(leechers):
        down = f"downloaded_{file_name}"
        if os.path.exists(down):
            down_hash = sha256sum(down)
            if down_hash != orig_hash:
                ok = False

    results.append((block_size, leechers, total_time, "OK" if ok else "ERRO"))

    # Encerra seeder
    seeder.terminate()
    time.sleep(1)

# -------------------------
# Salva resultados
# -------------------------
with open("resultados.csv", "w") as f:
    f.write("block_size,leechers,tempo,status\n")
    for r in results:
        f.write(f"{r[0]},{r[1]},{r[2]:.2f},{r[3]}\n")

print("\n✅ Testes concluídos! Resultados salvos em resultados.csv.")
