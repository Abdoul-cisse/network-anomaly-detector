import random
import time
import pandas as pd

def generate_ip(pool="normal"):
    if pool == "normal":
        # Simulate a small local subnet
        return f"192.168.1.{random.randint(10, 50)}"
    # Simulate completely random IP (e.g. spoofed)
    return f"{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}"

def generate_traffic(scenario="Normal", batch_size=500):
    """
    Génère un lot de paquets réseau syntéthiques.
    Trois scénarios supportés: Normal, DoS, Port Scan.
    """
    packets = []
    timestamp = time.time()
    
    # Paramètres d'attaque fixes pour simplifier la détection
    dos_target_ip = "192.168.1.10"
    dos_target_port = 80
    
    scan_source_ip = "10.0.0.5" # Attaquant
    scan_target_ip = "192.168.1.20"

    for i in range(batch_size):
        ts = timestamp + (i * 0.01)
        
        if scenario == "Normal":
            src_ip = generate_ip("normal")
            dst_ip = generate_ip("normal")
            src_port = random.randint(1024, 65535)
            # Ports web et services communs
            dst_port = random.choice([80, 443, 22, 53, 8080, 25, 110])
            
        elif scenario == "DoS":
            # 90% du trafic est de l'attaque DoS
            if random.random() < 0.9:
                src_ip = generate_ip("random") # IP Spoofée ou botnet
                dst_ip = dos_target_ip
                src_port = random.randint(1024, 65535)
                dst_port = dos_target_port
            else:
                 # Bruit de fond normal
                src_ip = generate_ip("normal")
                dst_ip = generate_ip("normal")
                src_port = random.randint(1024, 65535)
                dst_port = random.choice([80, 443, 22, 53, 8080])

        elif scenario == "Port Scan":
            # 80% du trafic est le scan de l'attaquant
            if random.random() < 0.8:
                src_ip = scan_source_ip
                dst_ip = scan_target_ip
                src_port = random.randint(1024, 65535)
                dst_port = random.randint(1, 1024) # Scan aléatoire des 1024 premiers ports
            else:
                # Bruit de fond normal
                src_ip = generate_ip("normal")
                dst_ip = generate_ip("normal")
                src_port = random.randint(1024, 65535)
                dst_port = random.choice([80, 443, 22, 53, 8080])

        packets.append({
            "Timestamp": ts,
            "Src_IP": src_ip,
            "Dst_IP": dst_ip,
            "Src_Port": src_port,
            "Dst_Port": dst_port,
            "Protocol": "TCP"
        })
        
    return pd.DataFrame(packets)
