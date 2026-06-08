# Todo App — GitOps Demo

Simple Todo App built with Python Flask + PostgreSQL, deployed via ArgoCD with Keycloak SSO and Vault secrets.

## Stack
- **App**: Python Flask + SQLAlchemy
- **Database**: PostgreSQL 15
- **Auth**: Keycloak OIDC (SSO)
- **Secrets**: HashiCorp Vault
- **GitOps**: ArgoCD
- **Ingress**: NGINX

## Deployment Waves

| Wave | Content | Depends on |
|------|---------|------------|
| pre-wave | Namespace, Secrets | Vault |
| wave-0 | PostgreSQL PVC + StatefulSet + Service | pre-wave |
| wave-1 | Flask Deployment + Service + Ingress | wave-0 |
| wave-2 | Keycloak Client Setup Job | Keycloak |
| wave-3 | ArgoCD Application CR | ArgoCD |

## Access
- App: http://todo.local
- Login: todo-user / user123 (via Keycloak)

## Repo Structure
```
todo-app/
├── app/                  # Flask source code
│   ├── app.py
│   ├── requirements.txt
│   ├── Dockerfile
│   └── templates/
│       └── index.html
├── manifests/            # Kubernetes manifests (GitOps)
│   ├── pre-wave/
│   ├── wave-0/
│   ├── wave-1/
│   ├── wave-2/
│   └── wave-3/
└── .github/workflows/    # CI — build & push Docker image
```
