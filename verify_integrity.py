import json
import hashlib
import os
import sys

def sha256sum(filename):
    h = hashlib.sha256()
    with open(filename, 'rb') as f:
        while chunk := f.read(8192):
            h.update(chunk)
    return h.hexdigest()

def verify_file(original_meta, downloaded_file):
    with open(original_meta, 'r') as f:
        meta = json.load(f)

    expected_hash = meta["hash"]
    expected_size = meta["size"]

    actual_hash = sha256sum(downloaded_file)
    actual_size = os.path.getsize(downloaded_file)

    print("\n===== Verificação de Integridade =====")
    print(f"Arquivo original: {meta['filename']}")
    print(f"Arquivo baixado:  {downloaded_file}")
    print(f"Tamanho esperado: {expected_size} bytes")
    print(f"Tamanho obtido:   {actual_size} bytes")
    print(f"Hash esperado:    {expected_hash}")
    print(f"Hash obtido:      {actual_hash}")

    if expected_size == actual_size and expected_hash == actual_hash:
        print("\n✅ Resultado: ARQUIVO INTEIRO E VÁLIDO")
    else:
        print("\n❌ Resultado: ARQUIVO CORROMPIDO OU INCOMPLETO")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Uso: python verify_integrity.py <arquivo_meta> <arquivo_baixado>")
        sys.exit(1)

    meta_file = sys.argv[1]
    downloaded = sys.argv[2]
    verify_file(meta_file, downloaded)
