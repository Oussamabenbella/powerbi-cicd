# 🚀 Power BI CI/CD Pipeline

Pipeline d'intégration et de déploiement continu pour vos rapports Power BI avec GitHub Actions.

## 📋 Table des matières

- [Vue d'ensemble](#-vue-densemble)
- [Prérequis](#-prérequis)
- [Architecture](#-architecture)
- [Configuration initiale](#-configuration-initiale)
- [Utilisation](#-utilisation)
- [Workflow de déploiement](#-workflow-de-déploiement)
- [Dépannage](#-dépannage)
- [Bonnes pratiques](#-bonnes-pratiques)

## 🎯 Vue d'ensemble

Ce projet permet d'automatiser le déploiement de rapports Power BI sur Power BI Service à travers plusieurs environnements (Dev, Test, Production) en utilisant :

- **GitHub Actions** pour l'orchestration CI/CD
- **Python** pour l'interaction avec l'API REST Power BI
- **Service Principal Azure AD** pour l'authentification sécurisée
- **Validation automatique** des rapports avant déploiement

### Fonctionnalités

✅ Déploiement automatique sur push vers `develop`, `test`, ou `main`  
✅ Validation des fichiers `.pbix` avant déploiement  
✅ Gestion multi-environnements (Dev → Test → Prod)  
✅ Approbation manuelle pour la production  
✅ Authentification sécurisée via Service Principal  
✅ Logs détaillés et notifications d'échec  

## 📦 Prérequis

### 1. Azure AD - Service Principal

Vous devez créer un Service Principal dans Azure AD avec les permissions Power BI appropriées.

#### Création du Service Principal

```powershell
# Connexion à Azure
az login

# Création du Service Principal
az ad sp create-for-rbac --name "PowerBI-CICD-SP" --role Contributor --scopes /subscriptions/{subscription-id}
```

**Notez les informations suivantes :**
- `appId` → **AZURE_CLIENT_ID**
- `password` → **AZURE_CLIENT_SECRET**
- `tenant` → **AZURE_TENANT_ID**

#### Configuration Power BI Service

1. Connectez-vous au [portail Power BI Admin](https://app.powerbi.com/admin-portal)
2. Allez dans **Paramètres du locataire** → **Paramètres du développeur**
3. Activez **"Autoriser les principaux de service à utiliser les API Power BI"**
4. Ajoutez votre Service Principal au groupe de sécurité autorisé

### 2. Power BI Workspaces

Créez 3 workspaces dans Power BI Service :

- **PowerBI-Dev** (Développement)
- **PowerBI-Test** (Test/Staging)
- **PowerBI-Prod** (Production)

#### Ajouter le Service Principal aux workspaces

Pour chaque workspace :

1. Ouvrez le workspace dans Power BI Service
2. Cliquez sur **Accès**
3. Ajoutez votre Service Principal avec le rôle **Membre** ou **Administrateur**

### 3. GitHub Repository

Créez un nouveau repository GitHub et clonez-le localement.

## 🏗️ Architecture

```
powerbi-cicd/
├── .github/
│   └── workflows/
│       └── deploy.yml          # Pipeline GitHub Actions
├── scripts/
│   ├── deploy_powerbi.py       # Script de déploiement Python
│   └── validate_report.py      # Script de validation
├── reports/
│   └── MonRapport.pbix         # Vos fichiers .pbix ici
├── config/
│   └── environments.json       # Configuration des environnements
├── .env.example                # Template de variables d'environnement
├── .gitignore                  # Fichiers à ignorer
├── requirements.txt            # Dépendances Python
└── README.md                   # Documentation
```

## ⚙️ Configuration initiale

### Étape 1 : Cloner ce projet

```bash
git clone https://github.com/votre-username/powerbi-cicd.git
cd powerbi-cicd
```

### Étape 2 : Configurer les secrets GitHub

Allez dans **Settings** → **Secrets and variables** → **Actions** de votre repository GitHub.

Ajoutez les secrets suivants :

| Secret | Description | Exemple |
|--------|-------------|---------|
| `AZURE_TENANT_ID` | ID du tenant Azure AD | `12345678-1234-1234-1234-123456789abc` |
| `AZURE_CLIENT_ID` | ID du Service Principal | `87654321-4321-4321-4321-cba987654321` |
| `AZURE_CLIENT_SECRET` | Secret du Service Principal | `votre-secret-ici` |
| `POWERBI_WORKSPACE_DEV` | Nom du workspace Dev | `PowerBI-Dev` |
| `POWERBI_WORKSPACE_TEST` | Nom du workspace Test | `PowerBI-Test` |
| `POWERBI_WORKSPACE_PROD` | Nom du workspace Prod | `PowerBI-Prod` |

### Étape 3 : Configurer les environnements GitHub (optionnel mais recommandé)

Pour activer l'approbation manuelle en production :

1. Allez dans **Settings** → **Environments**
2. Créez 3 environnements : `development`, `test`, `production`
3. Pour l'environnement `production` :
   - Activez **Required reviewers**
   - Ajoutez-vous comme reviewer

### Étape 4 : Ajouter vos rapports Power BI

Placez vos fichiers `.pbix` dans le dossier `reports/` :

```bash
cp /chemin/vers/MonRapport.pbix reports/
```

### Étape 5 : Pousser vers GitHub

```bash
git add .
git commit -m "Initial commit - Power BI CI/CD setup"
git push origin main
```

## 🎮 Utilisation

### Déploiement automatique

Le pipeline se déclenche automatiquement sur les événements suivants :

| Branche | Environnement | Déclencheur | Approbation |
|---------|---------------|-------------|-------------|
| `develop` | Dev | Push automatique | ❌ Non |
| `test` | Test | Push automatique | ❌ Non |
| `main` | Production | Push automatique | ✅ **Oui** |

### Workflow de développement

#### 1. Développement (branche `develop`)

```bash
# Créer/modifier un rapport
git checkout develop
cp MonRapport.pbix reports/

# Commit et push
git add reports/MonRapport.pbix
git commit -m "feat: ajout du rapport de ventes"
git push origin develop
```

→ **Déploiement automatique vers PowerBI-Dev**

#### 2. Test (branche `test`)

```bash
# Merger develop vers test
git checkout test
git merge develop
git push origin test
```

→ **Déploiement automatique vers PowerBI-Test**

#### 3. Production (branche `main`)

```bash
# Merger test vers main
git checkout main
git merge test
git push origin main
```

→ **Approbation manuelle requise** → Déploiement vers PowerBI-Prod

### Test local du script de déploiement

Pour tester le déploiement en local :

```bash
# Installer les dépendances
pip install -r requirements.txt

# Copier et configurer les variables d'environnement
cp .env.example .env
# Éditer .env avec vos valeurs

# Charger les variables et exécuter
export $(cat .env | xargs)
python scripts/deploy_powerbi.py
```

## 🔄 Workflow de déploiement

Le pipeline GitHub Actions exécute les étapes suivantes :

```mermaid
graph TD
    A[Push vers GitHub] --> B[Validation]
    B --> C{Validation OK?}
    C -->|Non| D[❌ Échec]
    C -->|Oui| E{Quelle branche?}
    E -->|develop| F[Déploiement Dev]
    E -->|test| G[Déploiement Test]
    E -->|main| H[Approbation manuelle]
    H --> I[Déploiement Prod]
    F --> J[✅ Succès]
    G --> J
    I --> J
```

### Détails des jobs

#### 1. **Validation** (`validate`)
- Vérifie l'existence des fichiers `.pbix`
- Valide la taille et l'intégrité des fichiers
- Exécute sur toutes les branches

#### 2. **Déploiement** (`deploy-dev`, `deploy-test`, `deploy-prod`)
- Authentification via Service Principal
- Récupération du workspace ID
- Upload du fichier `.pbix` via l'API REST
- Vérification du statut d'import
- Affichage de l'URL du rapport déployé

## 🔧 Dépannage

### Erreur : "Workspace not found"

**Cause :** Le nom du workspace ne correspond pas ou le Service Principal n'a pas accès.

**Solution :**
1. Vérifiez le nom exact du workspace dans Power BI Service
2. Vérifiez que le Service Principal est membre du workspace
3. Vérifiez la variable `POWERBI_WORKSPACE_XXX` dans les secrets GitHub

### Erreur : "Authentication failed"

**Cause :** Identifiants Azure AD incorrects.

**Solution :**
1. Vérifiez `AZURE_TENANT_ID`, `AZURE_CLIENT_ID`, `AZURE_CLIENT_SECRET`
2. Vérifiez que le Service Principal n'a pas expiré
3. Régénérez un nouveau secret si nécessaire :
   ```bash
   az ad sp credential reset --id <client-id>
   ```

### Erreur : "Import failed"

**Cause :** Problème avec le fichier `.pbix` ou les sources de données.

**Solution :**
1. Vérifiez que le fichier `.pbix` s'ouvre correctement dans Power BI Desktop
2. Vérifiez les connexions aux sources de données
3. Consultez les logs détaillés dans GitHub Actions

### Le workflow ne se déclenche pas

**Cause :** Configuration du trigger ou des chemins.

**Solution :**
1. Vérifiez que vos fichiers sont dans `reports/`
2. Vérifiez la branche sur laquelle vous poussez
3. Consultez l'onglet **Actions** dans GitHub pour voir les workflows

## 📚 Bonnes pratiques

### 1. Gestion des versions

- Utilisez des tags Git pour marquer les versions de production :
  ```bash
  git tag -a v1.0.0 -m "Release version 1.0.0"
  git push origin v1.0.0
  ```

### 2. Nommage des rapports

- Utilisez des noms descriptifs et cohérents
- Évitez les espaces et caractères spéciaux
- Exemple : `Ventes_Mensuelles_2024.pbix`

### 3. Sécurité

- ❌ Ne commitez **JAMAIS** de secrets dans le code
- ✅ Utilisez toujours GitHub Secrets
- ✅ Activez l'authentification à deux facteurs sur GitHub
- ✅ Limitez les permissions du Service Principal au strict nécessaire

### 4. Documentation

- Documentez les changements dans vos commits
- Utilisez des messages de commit descriptifs :
  ```bash
  git commit -m "feat: ajout du rapport de ventes Q1 2024"
  git commit -m "fix: correction des filtres de date"
  git commit -m "docs: mise à jour du README"
  ```

### 5. Tests

- Testez toujours en Dev avant de passer en Test
- Testez toujours en Test avant de passer en Prod
- Validez les rapports manuellement après déploiement

### 6. Rollback

En cas de problème en production, effectuez un rollback :

```bash
# Revenir à la version précédente
git revert HEAD
git push origin main

# Ou revenir à un commit spécifique
git reset --hard <commit-hash>
git push origin main --force
```

## 🔗 Ressources utiles

- [Power BI REST API Documentation](https://learn.microsoft.com/en-us/rest/api/power-bi/)
- [GitHub Actions Documentation](https://docs.github.com/en/actions)
- [Azure AD Service Principals](https://learn.microsoft.com/en-us/azure/active-directory/develop/app-objects-and-service-principals)
- [Power BI Admin Portal](https://app.powerbi.com/admin-portal)

## 📝 Licence

Ce projet est fourni à titre d'exemple. Adaptez-le selon vos besoins.

## 🤝 Contribution

Les contributions sont les bienvenues ! N'hésitez pas à ouvrir une issue ou une pull request.

---

**Créé avec ❤️ pour automatiser vos déploiements Power BI**
#   T e s t  
 