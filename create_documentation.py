import sys
import subprocess

def install_docx():
    try:
        import docx
    except ImportError:
        print("Installation de python-docx...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "python-docx"])

install_docx()

from docx import Document
from docx.shared import Pt
import os

def main():
    doc = Document()
    doc.add_heading('Documentation du Projet Network Anomaly Detector', 0)
    
    doc.add_paragraph("Ce document explique le rôle des différents fichiers du projet et contient leur code source complet.")
    
    files = {
        "app.py": {
            "role": "C'est l'interface principale de l'application, développée avec Streamlit. Elle s'occupe de l'affichage du tableau de bord interactif, lance les simulations de trafic, traite les lots de paquets, maintient l'historique de l'entropie et met à jour dynamiquement les graphiques et les alertes de sécurité."
        },
        "detector.py": {
            "role": "Cœur analytique du système. Ce module contient la logique mathématique. Il calcule l'entropie de Shannon sur différentes caractéristiques des paquets (IP Source, IP Destination, Port Destination) et applique des règles heuristiques basées sur des seuils empiriques pour détecter les tentatives de Déni de Service (DoS) et de Scan de Ports."
        },
        "simulator.py": {
            "role": "Moteur de simulation de trafic réseau. Il génère synthétiquement des lots de paquets selon trois scénarios distincts : un trafic 'Normal', une attaque de type 'DoS', et une attaque de type 'Port Scan'. Ce module est essentiel pour alimenter le détecteur de manière contrôlée sans avoir besoin d'une véritable capture réseau."
        }
    }
    
    for filename, info in files.items():
        doc.add_heading(filename, level=1)
        doc.add_paragraph(info['role'])
        doc.add_heading(f"Code source de {filename}:", level=2)
        
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                code = f.read()
        except Exception as e:
            code = f"Erreur de lecture du fichier : {e}"
            
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(12)
        run = p.add_run(code)
        run.font.name = 'Courier New'
        run.font.size = Pt(8)
        
    output_filename = 'Explication_et_Code_Projet.docx'
    doc.save(output_filename)
    print(f"Génération terminée ! Document sauvegardé sous : {output_filename}")

if __name__ == '__main__':
    main()
