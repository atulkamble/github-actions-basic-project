```
// git
cd Downloads
git clone https://github.com/atulkamble/github-actions-project.git
cd github-actions-project

// docker
docker buildx build --platform linux/arm64,linux/amd64 -t docker.io/atuljkamble/github-actions-project:latest --load --push .
docker images
docker run -d -p 8000:8000 atuljkamble/github-actions-project:latest
docker container ls
http://localhost:8000/

// kubernetes
eksctl create cluster --name mycluster --region us-east-1 --nodegroup-name mynodes --node-type t3.medium --nodes 2 --nodes-min 2 --nodes-max 2 --managed

aws eks update-kubeconfig --name mycluster --region us-east-1


kubectl get nodes 
kubectl apply -f deployment.yml
kubectl get deployments
kubectl get pods
kubectl get svc
kubectl apply -f services.yml
kubectl get svc inventory-app
kubectl get endpointslices -l kubernetes.io/service-name=inventory-app

http://ac710b40e88644c32992937afa70ed32-1158616037.us-east-1.elb.amazonaws.com/

eksctl delete cluster --name mycluster --region us-east-1
```

**Deploy to Amazon EKS from GitHub Actions**

1. **AWS IAM** — Add GitHub as an OIDC provider. Create a deployment role that trusts your repository’s `main` branch and grants `eks:DescribeCluster` on your cluster. [GitHub Docs](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws?ref=blog.rowanudell.com\&utm_source=chatgpt.com)
2. **Amazon EKS → Access** — With EKS API authentication enabled, add a `STANDARD` access entry for that role. Associate `AmazonEKSEditPolicy` scoped to the deployment namespace. [Amazon EKS](https://docs.aws.amazon.com/eks/latest/userguide/setting-up-access-entries.html?utm_source=chatgpt.com)
3. **GitHub Actions** — Set `id-token: write` and `contents: read`. Use `aws-actions/configure-aws-credentials` to assume the IAM role, then deploy from a runner that can reach the cluster endpoint. [GitHub Docs](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws?ref=blog.rowanudell.com\&utm_source=chatgpt.com)

```bash
aws eks update-kubeconfig --name "$EKS_CLUSTER_NAME" --region "$AWS_REGION"
kubectl apply -n "$K8S_NAMESPACE" -f k8s/
```
Add this `deploy-eks` job under `jobs:` in your existing GitHub Actions workflow. It deploys `k8s/deployment.yml` and `k8s/services.yml` on pushes to `main`.

```yaml
  deploy-eks:
    if: github.event_name == 'push' && github.ref == 'refs/heads/main'
    runs-on: ubuntu-24.04

    permissions:
      contents: read
      id-token: write

    env:
      AWS_REGION: ${{ vars.AWS_REGION }}
      EKS_CLUSTER_NAME: ${{ vars.EKS_CLUSTER_NAME }}
      K8S_NAMESPACE: default

    steps:
      - name: Checkout repository
        uses: actions/checkout@v6

      - name: Authenticate to AWS
        uses: aws-actions/configure-aws-credentials@v6.3.2
        with:
          role-to-assume: ${{ vars.AWS_ROLE_ARN }}
          aws-region: ${{ env.AWS_REGION }}

      - name: Connect to EKS
        run: |
          aws eks update-kubeconfig \
            --name "$EKS_CLUSTER_NAME" \
            --region "$AWS_REGION"

      - name: Deploy and verify rollout
        run: |
          kubectl apply -n "$K8S_NAMESPACE" \
            -f k8s/deployment.yml \
            -f k8s/services.yml

          kubectl rollout status -n "$K8S_NAMESPACE" \
            -f k8s/deployment.yml --timeout=5m
```

**GitHub → Settings → Secrets and variables → Actions → Variables**

| Variable | Value |
|---|---|
| `AWS_ROLE_ARN` | Your GitHub OIDC role ARN, such as `arn:aws:iam::123456789012:role/github-eks-deploy` |
| `AWS_REGION` | Your EKS cluster’s region, such as `us-east-1` |
| `EKS_CLUSTER_NAME` | Your exact EKS cluster name |

- **Build order:** Add `needs: build` under `deploy-eks` if your image build-and-push job ID is `build`. Use the actual job ID and make sure `deployment.yml` points to the image tag that job pushed.
- **Trigger:** Your existing workflow must include a push trigger for `main`.
- **AWS access:** The IAM role needs `eks:DescribeCluster` and an EKS access entry with deploy permissions in `default`, or whichever namespace you set. For a private-only EKS endpoint, use a runner with network access to it. [docs.aws.amazon.com](https://docs.aws.amazon.com/eks/latest/userguide/access-policy-permissions.html?utm_source=chatgpt.com)

GitHub Actions uses OIDC to assume the AWS role with temporary credentials. [docs.github.com](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws?ref=blog.rowanudell.com\&utm_source=chatgpt.com)
