from peer import Peer
import threading

def start_peer(config):
    p = Peer(config)
    p.start()

if __name__ == "__main__":
    threading.Thread(target=start_peer, args=("peer1.json",)).start()
    threading.Thread(target=start_peer, args=("peer2.json",)).start()
