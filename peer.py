import socket
import threading
import json
import os
import hashlib
import time

# ==============================
# Utilidades e logging
# ==============================

def sha256sum(filename):
    h = hashlib.sha256()
    with open(filename, 'rb') as f:
        while chunk := f.read(8192):
            h.update(chunk)
    return h.hexdigest()

def log(peer, msg):
    """Imprime e salva mensagem no log"""
    timestamp = time.strftime("%H:%M:%S")
    line = f"[{timestamp}] [{peer}] {msg}"
    print(line)
    with open(f"{peer}.log", "a", encoding="utf-8") as f:
        f.write(line + "\n")

# ==============================
# Gerenciador de blocos
# ==============================

class BlockManager:
    def __init__(self, filename, block_size):
        self.filename = filename
        self.block_size = block_size
        self.blocks_dir = f"blocks_{filename}"
        os.makedirs(self.blocks_dir, exist_ok=True)

    def split_file(self):
        """Divide o arquivo em blocos fixos"""
        blocks = []
        with open(self.filename, "rb") as f:
            i = 0
            while True:
                data = f.read(self.block_size)
                if not data:
                    break
                block_name = os.path.join(self.blocks_dir, f"block_{i}")
                with open(block_name, "wb") as bf:
                    bf.write(data)
                blocks.append(block_name)
                i += 1
        return len(blocks)

    def get_block(self, index):
        block_name = os.path.join(self.blocks_dir, f"block_{index}")
        if os.path.exists(block_name):
            with open(block_name, "rb") as f:
                return f.read()
        return None

    def save_block(self, index, data):
        block_name = os.path.join(self.blocks_dir, f"block_{index}")
        with open(block_name, "wb") as f:
            f.write(data)

    def combine_blocks(self, output_file):
        with open(output_file, "wb") as out:
            i = 0
            while True:
                block_name = os.path.join(self.blocks_dir, f"block_{i}")
                if not os.path.exists(block_name):
                    break
                with open(block_name, "rb") as f:
                    out.write(f.read())
                i += 1
        log("SYSTEM", f"Arquivo reconstruído: {output_file}")

# ==============================
# Servidor (envia blocos)
# ==============================

def server_thread(name, host, port, block_manager):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind((host, port))
    s.listen()
    log(name, f"Servidor ouvindo em {host}:{port}")
    while True:
        conn, addr = s.accept()
        threading.Thread(target=handle_client, args=(name, conn, addr, block_manager)).start()

def handle_client(name, conn, addr, block_manager):
    try:
        data = conn.recv(1024)
        if not data:
            return
        block_index = int(data.decode())
        block_data = block_manager.get_block(block_index)
        if block_data:
            conn.sendall(block_data)
            log(name, f"Enviou bloco {block_index} para {addr}")
        else:
            log(name, f"Solicitação de bloco inexistente {block_index} de {addr}")
    except Exception as e:
        log(name, f"Erro ao enviar bloco: {e}")
    finally:
        conn.close()

# ==============================
# Cliente (solicita blocos)
# ==============================

def request_block(name, peer_host, peer_port, block_index):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.connect((peer_host, peer_port))
        s.sendall(str(block_index).encode())
        data = b""
        while True:
            chunk = s.recv(1024)
            if not chunk:
                break
            data += chunk
        return data
    except Exception as e:
        log(name, f"Erro ao requisitar bloco {block_index} de {peer_host}:{peer_port}: {e}")
        return None
    finally:
        s.close()

# ==============================
# Função principal do Peer
# ==============================

def main(config_file):
    with open(config_file, "r") as f:
        config = json.load(f)

    name = config["peer_id"]
    host = config["ip"]
    port = config["port"]
    neighbors = config["neighbors"]
    file_name = config["file"]
    block_size = config["block_size"]
    mode = config["mode"]

    # Limpa o log anterior
    if os.path.exists(f"{name}.log"):
        os.remove(f"{name}.log")

    log(name, f"Iniciando Peer ({mode}) em {host}:{port}")
    block_manager = BlockManager(file_name, block_size)

    # Seeder: divide o arquivo e cria o metadado
    if mode == "seeder":
        total_blocks = block_manager.split_file()
        meta = {"file": file_name, "block_size": block_size, "total_blocks": total_blocks}
        with open(file_name + ".meta.json", "w") as f:
            json.dump(meta, f)
        log(name, f"Arquivo dividido em {total_blocks} blocos.")
    else:
        # Leecher: carrega o metadado existente
        with open(file_name + ".meta.json", "r") as f:
            meta = json.load(f)
        total_blocks = meta["total_blocks"]
        log(name, f"Esperando {total_blocks} blocos no total.")

    # Thread de servidor
    threading.Thread(target=server_thread, args=(name, host, port, block_manager), daemon=True).start()

    # Seeder apenas serve blocos
    if mode == "seeder":
        while True:
            time.sleep(2)

    # Leecher solicita blocos em sequência
    for i in range(total_blocks):
        block_path = os.path.join(block_manager.blocks_dir, f"block_{i}")
        if not os.path.exists(block_path):
            for n in neighbors:
                data = request_block(name, n["ip"], n["port"], i)
                if data:
                    block_manager.save_block(i, data)
                    log(name, f"Recebeu bloco {i} de {n['ip']}:{n['port']}")
                    break
            else:
                log(name, f"❌ Falha ao obter bloco {i}")

    # Reconstrói e valida
    output_file = "downloaded_" + file_name
    block_manager.combine_blocks(output_file)

    if os.path.exists(file_name):
        orig_hash = sha256sum(file_name)
        down_hash = sha256sum(output_file)
        if orig_hash == down_hash:
            log(name, f"✅ Arquivo reconstruído com sucesso e validado (SHA-256 idêntico).")
        else:
            log(name, f"⚠️ Arquivo reconstruído mas com hash diferente!")

if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        print("Uso: python peer.py <arquivo_config.json>")
        sys.exit(1)
    main(sys.argv[1])
