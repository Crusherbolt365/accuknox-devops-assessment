# AccuKnox DevOps Trainee Assessment

Containerized [Wisecow](https://github.com/nyrahul/wisecow) and two Python utilities. The original application and Apache 2.0 license are included.

## Architecture

A non-root Debian container runs the upstream Bash application on port 4499. A two-replica Kubernetes Deployment is exposed through a ClusterIP Service. An NGINX Ingress terminates TLS using a Kubernetes TLS Secret; traffic from the ingress to the service is HTTP inside the cluster. GitHub Actions builds and pushes SHA-tagged and latest images to GHCR on pushes to `main`. Deployment is optional and uses the exact commit image after a successful build.

## Run locally

```sh
docker build -t wisecow .
docker run --rm -p 4499:4499 wisecow
curl http://localhost:4499/
```

## Kubernetes and TLS

Prerequisites: a Kubernetes cluster, kubectl, an NGINX ingress controller, DNS pointing to the ingress address, and a certificate and private key for the hostname. Make the GHCR package public or configure an imagePullSecret. Replace `wisecow.example.com` in `k8s/ingress.yaml` with your domain. The example certificate Secret is intentionally not committed.

```sh
kubectl apply -f k8s/namespace.yaml
kubectl -n wisecow create secret tls wisecow-tls --cert=fullchain.pem --key=privkey.pem
kubectl apply -f k8s/deployment.yaml -f k8s/service.yaml -f k8s/ingress.yaml
kubectl -n wisecow rollout status deployment/wisecow
curl https://wisecow.example.com/
```

For a quick service-only check without ingress, run `kubectl -n wisecow port-forward svc/wisecow 8080:80` and visit `http://localhost:8080`. This connection is HTTP. Replace the image in `k8s/deployment.yaml` if using a different repository.

## CI/CD setup

GitHub Actions uses the built-in `GITHUB_TOKEN` to push to GHCR. After the first successful build, set the package visibility to public or configure cluster image pull credentials. To enable deployment, create repository variable `ENABLE_DEPLOY` with value `true` and a `production` environment secret `KUBE_CONFIG` containing a complete kubeconfig for a cluster reachable by GitHub-hosted runners. Use a dedicated, least-privilege cluster identity. The workflow creates the namespace and applies the Deployment and Service, then updates the image and waits for rollout; the ingress and TLS Secret are provisioned separately as above. Configure environment protection rules as needed. Cluster access and a real hostname/certificate must be supplied before deployment and TLS can work.

## Problem 2: two utilities

These scripts use only Python 3's standard library.

1. Linux system health (CPU sampled over one second, available memory, disk usage and process count):

   ```sh
   python3 scripts/system_health.py --cpu 80 --memory 80 --disk 80 --processes 1000 --path /
   ```

   Returns 0 for healthy, 1 when any value exceeds its threshold, and 2 on collection errors. Output can be redirected to a log file. Requires Linux `/proc`.

2. Apache/Nginx common or combined access log report:

   ```sh
   python3 scripts/log_analyzer.py /var/log/nginx/access.log --top 5
   ```

   Reports valid requests, 404s, most requested paths, top client IPs and unparsed lines. Returns 2 if the log cannot be read. Counts are based on the client address recorded in the log, which may be a proxy.

## Validation

Run `python -m unittest discover -s tests -v`. A live deployment needs the external prerequisites above; publishing files alone does not establish that the cluster, TLS endpoint, or CI deployment works.
