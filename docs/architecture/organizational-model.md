# P1-01 : Organizational Model

## Objectif

Définir la structure organisationnelle d'Agent Fabric avant d'implémenter l'authentification, les autorisations et le contexte d'exécution.

Cette étape établit les frontières d'isolation entre clients, environnements, workspaces et utilisateurs. Ces frontières seront ensuite appliquées par le backend et PostgreSQL RLS.

---

## 1. Modèle organisationnel cible

Agent Fabric adopte une architecture single-tenant par client, avec plusieurs environnements et workspaces à l'intérieur de chaque instance client.

### Distinctions importantes

| Entité | Description |
|---|---|
| **Client** | Organisation cliente et frontière principale d'isolation |
| **Environment** | Contexte de déploiement et d'exécution (DEV, TEST, PROD) |
| **Workspace** | Espace de travail regroupant agents, workflows, modèles et ressources d'une équipe ou d'un projet |
| **User** | Identité humaine authentifiée |
| **WorkspaceMembership** | Relation entre un utilisateur et un workspace, avec un rôle attribué |

**Note importante :** Un utilisateur peut appartenir à plusieurs workspaces et disposer de rôles différents dans chacun.

---

## 2. Entités et responsabilités

### 2.1 Client

Représente l'organisation qui utilise Agent Fabric.

**Champs recommandés :**

| Champ | Type | Contrainte |
|---|---|---|
| `id` | UUID | PK |
| `name` | VARCHAR(200) | NonNullable |
| `slug` | VARCHAR(100) | UNIQUE, NonNullable |
| `status` | ACTIVE \| SUSPENDED \| DELETED | Default: ACTIVE |
| `created_at` | TIMESTAMP | NonNullable |
| `updated_at` | TIMESTAMP | NonNullable |

---

### 2.2 Environment

Les environnements sont indépendants dans leurs configurations et leurs politiques.

**Entité Environment :**

| Champ | Type | Contrainte |
|---|---|---|
| `id` | UUID | PK |
| `client_id` | UUID | FK vers clients(id) |
| `name` | VARCHAR(100) | NonNullable |
| `type` | DEV \| TEST \| PROD | NonNullable |
| `status` | ACTIVE \| SUSPENDED | Default: ACTIVE |
| `created_at` | TIMESTAMP | NonNullable |
| `updated_at` | TIMESTAMP | NonNullable |

**Contraintes :**

- `UNIQUE(client_id, name)`
- `UNIQUE(client_id, type)`

**Pour le MVP :** Un environnement de chaque type par client suffit.

---

### 2.3 Workspace

Un workspace appartient à un client et à un environnement.

**Entité Workspace :**

| Champ | Type | Contrainte |
|---|---|---|
| `id` | UUID | PK |
| `client_id` | UUID | FK vers clients(id) |
| `environment_id` | UUID | FK vers environments(id) |
| `name` | VARCHAR(200) | NonNullable |
| `slug` | VARCHAR(100) | NonNullable |
| `description` | TEXT | Nullable |
| `status` | ACTIVE \| ARCHIVED | Default: ACTIVE |
| `created_at` | TIMESTAMP | NonNullable |
| `updated_at` | TIMESTAMP | NonNullable |

**Contraintes :**

- `UNIQUE(environment_id, slug)`
- **La relation entre `client_id` et `environment_id` doit être validée par une contrainte composite ou par une règle d'intégrité équivalente :** un workspace ne peut pas référencer un environnement d'un autre client.

---

### 2.4 User

L'utilisateur représente une identité humaine, indépendamment de ses appartenances aux workspaces.

**Entité User :**

| Champ | Type | Contrainte |
|---|---|---|
| `id` | UUID | PK |
| `external_subject` | VARCHAR(255) | UNIQUE, Nullable |
| `email` | VARCHAR(320) | UNIQUE |
| `display_name` | VARCHAR(200) | NonNullable |
| `status` | ACTIVE \| DISABLED | Default: ACTIVE |
| `created_at` | TIMESTAMP | NonNullable |
| `updated_at` | TIMESTAMP | NonNullable |

**Note :** `external_subject` permettra de rattacher ultérieurement l'utilisateur à Microsoft Entra ID.

**Ne stocke pas** les mots de passe dans cette table si l'authentification est déléguée à Entra ID.

---

### 2.5 WorkspaceMembership

**Entité WorkspaceMembership :**

| Champ | Type | Contrainte |
|---|---|---|
| `id` | UUID | PK |
| `workspace_id` | UUID | FK vers workspaces(id) |
| `user_id` | UUID | FK vers users(id) |
| `role` | OWNER \| ADMIN \| ARCHITECT \| DEVELOPER \| VIEWER | NonNullable |
| `status` | ACTIVE \| SUSPENDED | Default: ACTIVE |
| `created_at` | TIMESTAMP | NonNullable |
| `updated_at` | TIMESTAMP | NonNullable |

**Contrainte :**

- `UNIQUE(workspace_id, user_id)`

**Note :** Le rôle est attaché à l'appartenance au workspace, pas directement à l'utilisateur.

---

## 3. Relations entre les entités

```mermaid
flowchart LR
    CLIENT(uuid|PK|id|name|slug|UK|status) 
    ENVIRONMENT(uuid|PK|uuid|client_id|FK|name|type|status)
    WORKSPACE(uuid|PK|uuid|client_id|FK|environment_id|FK|name|slug|status)
    USER(uuid|PK|uuid|external_subject|UK|email|UK|display_name|status)
    WORKSPACE_MEMBERSHIP(uuid|PK|uuid|workspace_id|FK|user_id|FK|role|status)

    CLIENT -->|contains| ENVIRONMENT
    ENVIRONMENT -->|hosts| WORKSPACE
    WORKSPACE -->|belongs_to| CLIENT
    USER -->|belongs_to| WORKSPACE_MEMBERSHIP
    WORKSPACE -->|has| WORKSPACE_MEMBERSHIP
    USER -->|shares| WORKSPACE_MEMBERSHIP
```

---

## 4. Règles d'architecture et de sécurité

Ces règles sont obligatoires dès le premier modèle de données.

1. Un workspace appartient à un seul client.
2. Un workspace appartient à un seul environnement.
3. Un utilisateur peut appartenir à plusieurs workspaces.
4. Une appartenance possède un seul rôle principal.
5. Un utilisateur désactivé ne peut pas lancer d'exécution.
6. Un workspace suspendu ne peut pas accepter de nouvelles exécutions.
7. Le client et le workspace actifs sont déterminés par le contexte authentifié côté serveur.
8. Un agent ne peut jamais choisir lui-même son `client_id`, son `user_id` ou ses permissions.
9. Les identifiants fournis par le frontend ne constituent jamais une preuve d'autorisation.
10. Toute requête métier doit être exécutée dans un contexte organisationnel validé.

**Décision importante :** Le modèle organisationnel et le RBAC sont deux responsabilités distinctes. L'appartenance indique où l'utilisateur travaille ; le RBAC détermine ce qu'il a le droit d'y faire.

---

## 5. Structure des fichiers à créer

Dans `backend/src/agent_fabric/modules/` :

```
modules/
└── organization/
    ├── __init__.py
    ├── models.py
    ├── schemas.py
    ├── repository.py
    ├── service.py
    └── exceptions.py
```

### Responsabilités par fichier

| Fichier | Responsabilité |
|---|---|
| `models.py` | Modèles SQLAlchemy |
| `schemas.py` | Schémas Pydantic |
| `repository.py` | Accès aux données |
| `service.py` | Règles métier |
| `exceptions.py` | Exceptions du domaine |

Les routes API seront ajoutées dans une étape suivante, après stabilisation des contrats du domaine.