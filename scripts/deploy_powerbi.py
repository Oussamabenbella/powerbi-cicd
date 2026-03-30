"""
Power BI Deployment Script
Authentifie via Service Principal et déploie un rapport .pbix sur Power BI Service
"""

import requests
import json
import sys
import os
from pathlib import Path


class PowerBIDeployer:
    """Classe pour gérer le déploiement de rapports Power BI via l'API REST"""
    
    def __init__(self, tenant_id, client_id, client_secret):
        self.tenant_id = tenant_id
        self.client_id = client_id
        self.client_secret = client_secret
        self.access_token = None
        self.base_url = "https://api.powerbi.com/v1.0/myorg"
        
    def authenticate(self):
        """Authentification via Service Principal Azure AD"""
        print("🔐 Authentification en cours...")
        
        auth_url = f"https://login.microsoftonline.com/{self.tenant_id}/oauth2/v2.0/token"
        
        headers = {
            'Content-Type': 'application/x-www-form-urlencoded'
        }
        
        body = {
            'grant_type': 'client_credentials',
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'scope': 'https://analysis.windows.net/powerbi/api/.default'
        }
        
        try:
            response = requests.post(auth_url, headers=headers, data=body)
            response.raise_for_status()
            
            self.access_token = response.json()['access_token']
            print("✅ Authentification réussie")
            return True
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Erreur d'authentification: {e}")
            if hasattr(e.response, 'text'):
                print(f"Détails: {e.response.text}")
            return False
    
    def get_workspace_id(self, workspace_name):
        """Récupère l'ID d'un workspace par son nom"""
        print(f"🔍 Recherche du workspace '{workspace_name}'...")
        
        headers = {
            'Authorization': f'Bearer {self.access_token}'
        }
        
        try:
            response = requests.get(f"{self.base_url}/groups", headers=headers)
            response.raise_for_status()
            
            workspaces = response.json()['value']
            
            for workspace in workspaces:
                if workspace['name'] == workspace_name:
                    workspace_id = workspace['id']
                    print(f"✅ Workspace trouvé: {workspace_id}")
                    return workspace_id
            
            print(f"❌ Workspace '{workspace_name}' non trouvé")
            return None
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Erreur lors de la récupération du workspace: {e}")
            return None
    
    def check_report_exists(self, workspace_id, report_name):
        """Vérifie si un rapport existe déjà dans le workspace"""
        headers = {
            'Authorization': f'Bearer {self.access_token}'
        }
        
        try:
            response = requests.get(
                f"{self.base_url}/groups/{workspace_id}/reports",
                headers=headers
            )
            response.raise_for_status()
            
            reports = response.json()['value']
            
            for report in reports:
                if report['name'] == report_name:
                    return report['id']
            
            return None
            
        except requests.exceptions.RequestException as e:
            print(f"⚠️ Erreur lors de la vérification du rapport: {e}")
            return None
    
    def delete_report(self, workspace_id, report_id):
        """Supprime un rapport existant"""
        print(f"🗑️ Suppression de l'ancien rapport...")
        
        headers = {
            'Authorization': f'Bearer {self.access_token}'
        }
        
        try:
            response = requests.delete(
                f"{self.base_url}/groups/{workspace_id}/reports/{report_id}",
                headers=headers
            )
            response.raise_for_status()
            print("✅ Ancien rapport supprimé")
            return True
            
        except requests.exceptions.RequestException as e:
            print(f"⚠️ Erreur lors de la suppression: {e}")
            return False
    
    def upload_report(self, workspace_id, pbix_path, report_name, overwrite=True):
        """Upload un fichier .pbix vers Power BI Service"""
        print(f"📤 Déploiement du rapport '{report_name}'...")
        
        if not os.path.exists(pbix_path):
            print(f"❌ Fichier non trouvé: {pbix_path}")
            return False
        
        # Vérifier si le rapport existe déjà
        if overwrite:
            existing_report_id = self.check_report_exists(workspace_id, report_name)
            if existing_report_id:
                self.delete_report(workspace_id, existing_report_id)
        
        headers = {
            'Authorization': f'Bearer {self.access_token}'
        }
        
        # Préparer le fichier pour l'upload
        with open(pbix_path, 'rb') as f:
            files = {
                'file': (os.path.basename(pbix_path), f, 'application/octet-stream')
            }
            
            # Paramètres de l'import
            params = {
                'datasetDisplayName': report_name,
                'nameConflict': 'CreateOrOverwrite' if overwrite else 'Abort'
            }
            
            try:
                response = requests.post(
                    f"{self.base_url}/groups/{workspace_id}/imports",
                    headers=headers,
                    files=files,
                    params=params
                )
                response.raise_for_status()
                
                import_id = response.json()['id']
                print(f"✅ Import lancé: {import_id}")
                
                # Vérifier le statut de l'import
                return self.check_import_status(workspace_id, import_id)
                
            except requests.exceptions.RequestException as e:
                print(f"❌ Erreur lors de l'upload: {e}")
                if hasattr(e.response, 'text'):
                    print(f"Détails: {e.response.text}")
                return False
    
    def check_import_status(self, workspace_id, import_id, max_attempts=30):
        """Vérifie le statut d'un import"""
        import time
        
        headers = {
            'Authorization': f'Bearer {self.access_token}'
        }
        
        for attempt in range(max_attempts):
            try:
                response = requests.get(
                    f"{self.base_url}/groups/{workspace_id}/imports/{import_id}",
                    headers=headers
                )
                response.raise_for_status()
                
                import_state = response.json()['importState']
                
                if import_state == 'Succeeded':
                    print("✅ Déploiement réussi!")
                    
                    # Afficher les détails du rapport
                    if 'reports' in response.json() and response.json()['reports']:
                        report = response.json()['reports'][0]
                        print(f"📊 Rapport ID: {report['id']}")
                        print(f"📊 Rapport Nom: {report['name']}")
                        print(f"🔗 URL: {report.get('webUrl', 'N/A')}")
                    
                    return True
                    
                elif import_state == 'Failed':
                    print("❌ Le déploiement a échoué")
                    return False
                    
                else:
                    print(f"⏳ Import en cours... ({import_state}) - Tentative {attempt + 1}/{max_attempts}")
                    time.sleep(2)
                    
            except requests.exceptions.RequestException as e:
                print(f"⚠️ Erreur lors de la vérification du statut: {e}")
                time.sleep(2)
        
        print("❌ Timeout: l'import a pris trop de temps")
        return False


def main():
    """Point d'entrée principal du script"""
    
    # Récupération des variables d'environnement
    tenant_id = os.getenv('AZURE_TENANT_ID')
    client_id = os.getenv('AZURE_CLIENT_ID')
    client_secret = os.getenv('AZURE_CLIENT_SECRET')
    workspace_name = os.getenv('POWERBI_WORKSPACE_NAME')
    pbix_path = os.getenv('PBIX_FILE_PATH')
    report_name = os.getenv('REPORT_NAME')
    
    # Validation des paramètres
    missing_params = []
    if not tenant_id:
        missing_params.append('AZURE_TENANT_ID')
    if not client_id:
        missing_params.append('AZURE_CLIENT_ID')
    if not client_secret:
        missing_params.append('AZURE_CLIENT_SECRET')
    if not workspace_name:
        missing_params.append('POWERBI_WORKSPACE_NAME')
    if not pbix_path:
        missing_params.append('PBIX_FILE_PATH')
    if not report_name:
        missing_params.append('REPORT_NAME')
    
    if missing_params:
        print("❌ Variables d'environnement manquantes:")
        for param in missing_params:
            print(f"  - {param}")
        sys.exit(1)
    
    print("=" * 60)
    print("🚀 DÉPLOIEMENT POWER BI")
    print("=" * 60)
    print(f"📁 Fichier: {pbix_path}")
    print(f"📊 Rapport: {report_name}")
    print(f"🏢 Workspace: {workspace_name}")
    print("=" * 60)
    
    # Initialisation du deployer
    deployer = PowerBIDeployer(tenant_id, client_id, client_secret)
    
    # Authentification
    if not deployer.authenticate():
        sys.exit(1)
    
    # Récupération du workspace ID
    workspace_id = deployer.get_workspace_id(workspace_name)
    if not workspace_id:
        sys.exit(1)
    
    # Déploiement du rapport
    success = deployer.upload_report(workspace_id, pbix_path, report_name)
    
    if success:
        print("\n" + "=" * 60)
        print("✅ DÉPLOIEMENT TERMINÉ AVEC SUCCÈS")
        print("=" * 60)
        sys.exit(0)
    else:
        print("\n" + "=" * 60)
        print("❌ ÉCHEC DU DÉPLOIEMENT")
        print("=" * 60)
        sys.exit(1)


if __name__ == "__main__":
    main()
