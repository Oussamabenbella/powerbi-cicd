"""
Script de validation des rapports Power BI
Vérifie la structure et la validité des fichiers PBIP/PBIX
"""

import os
import sys
import json
from pathlib import Path


def validate_pbix_file(pbix_path):
    """Valide qu'un fichier .pbix existe et est accessible"""
    print(f"🔍 Validation du fichier: {pbix_path}")
    
    if not os.path.exists(pbix_path):
        print(f"❌ Fichier non trouvé: {pbix_path}")
        return False
    
    file_size = os.path.getsize(pbix_path)
    
    if file_size == 0:
        print("❌ Le fichier est vide")
        return False
    
    if file_size > 1024 * 1024 * 1024:  # 1 GB
        print(f"⚠️ Attention: fichier volumineux ({file_size / (1024*1024):.2f} MB)")
    
    print(f"✅ Fichier valide ({file_size / (1024*1024):.2f} MB)")
    return True


def validate_pbip_structure(pbip_folder):
    """Valide la structure d'un projet PBIP"""
    print(f"🔍 Validation de la structure PBIP: {pbip_folder}")
    
    if not os.path.exists(pbip_folder):
        print(f"❌ Dossier non trouvé: {pbip_folder}")
        return False
    
    # Vérifier les fichiers essentiels d'un PBIP
    required_files = [
        '.pbip',
        'definition.pbir'
    ]
    
    found_files = []
    for root, dirs, files in os.walk(pbip_folder):
        for file in files:
            if any(file.endswith(ext) for ext in required_files):
                found_files.append(file)
    
    if not found_files:
        print("⚠️ Aucun fichier PBIP détecté")
        return False
    
    print(f"✅ Structure PBIP valide ({len(found_files)} fichiers trouvés)")
    return True


def check_file_encoding(file_path):
    """Vérifie l'encodage des fichiers JSON/texte"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        return True
    except UnicodeDecodeError:
        print(f"⚠️ Problème d'encodage détecté dans: {file_path}")
        return False


def main():
    """Point d'entrée principal"""
    
    file_path = os.getenv('FILE_TO_VALIDATE')
    
    if not file_path:
        print("❌ Variable FILE_TO_VALIDATE non définie")
        sys.exit(1)
    
    print("=" * 60)
    print("🔍 VALIDATION DU RAPPORT POWER BI")
    print("=" * 60)
    
    # Déterminer le type de fichier
    if file_path.endswith('.pbix'):
        success = validate_pbix_file(file_path)
    elif os.path.isdir(file_path):
        success = validate_pbip_structure(file_path)
    else:
        print(f"❌ Type de fichier non reconnu: {file_path}")
        success = False
    
    print("=" * 60)
    
    if success:
        print("✅ VALIDATION RÉUSSIE")
        sys.exit(0)
    else:
        print("❌ VALIDATION ÉCHOUÉE")
        sys.exit(1)


if __name__ == "__main__":
    main()
