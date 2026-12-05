# smartdom-gitops

Working GitOps repository for lab 7 (variant 15): ules service, namespace gitops15, port 8095, 3 replicas.

- pp/ - Python service and Dockerfile.
- infra/ - Deployment and Service, Argo CD watches this directory.
- .github/workflows/ci.yml - tests, build/push image to GHCR by github.sha, bump tag in infra/deployment.yaml.

Terraform (namespace + ConfigMap) lives in the course repository 	ask_07/src/terraform.