import os
import json
import hashlib
import random

def generate_file(filename, size_bytes):
    """Cria arquivo com conteúdo aleatório/único."""
    with open(filename, "wb") as f:
        f.write(os.urandom(size_bytes))
    print(f"Arquivo {filename} criado com {size_bytes} bytes.")

def sha256sum(filename):
    """Calcula hash SHA-256 do arquivo."""
    h = hashlib.sha256()
    with open(filename, 'rb') as f:
        while chunk := f.read(8192):
            h.update(chunk)
    return h.hexdigest()

def generate_metadata(filename, block_size):
    """Gera metadado JSON contendo tamanho, hash e número de blocos."""
    file_size = os.path.getsize(filename)
    num_blocks = (file_size + block_size - 1) // block_size
    metadata = {
        "filename": filename,
        "size": file_size,
        "block_size": block_size,
        "num_blocks": num_blocks,
        "hash": sha256sum(filename)
    }
    meta_file = filename + ".meta.json"
    with open(meta_file, "w") as f:
        json.dump(metadata, f, indent=4)
    print(f"Metadado gerado: {meta_file}")

def setup_test_files():
    """Gera os arquivos padrão (A, B, C) com tamanhos definidos na tabela."""
    test_cases = [
        ("FileA.bin", 10 * 1024),        # 10 KB
        ("FileB.bin", 1 * 1024 * 1024),  # 1 MB
        ("FileC.bin", 10 * 1024 * 1024)  # 10 MB
    ]

    for filename, size in test_cases:
        generate_file(filename, size)
        generate_metadata(filename, 1024)  # bloco padrão 1 KB

if __name__ == "__main__":
    setup_test_files()
