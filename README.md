**Deploy to Amazon EKS from GitHub Actions**

1. **AWS IAM** — Add GitHub as an OIDC provider. Create a deployment role that trusts your repository’s `main` branch and grants `eks:DescribeCluster` on your cluster. [GitHub Docs](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws?ref=blog.rowanudell.com\&utm_source=chatgpt.com)
2. **Amazon EKS → Access** — With EKS API authentication enabled, add a `STANDARD` access entry for that role. Associate `AmazonEKSEditPolicy` scoped to the deployment namespace. [Amazon EKS](https://docs.aws.amazon.com/eks/latest/userguide/setting-up-access-entries.html?utm_source=chatgpt.com)
3. **GitHub Actions** — Set `id-token: write` and `contents: read`. Use `aws-actions/configure-aws-credentials` to assume the IAM role, then deploy from a runner that can reach the cluster endpoint. [GitHub Docs](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws?ref=blog.rowanudell.com\&utm_source=chatgpt.com)

```bash
aws eks update-kubeconfig --name "$EKS_CLUSTER_NAME" --region "$AWS_REGION"
kubectl apply -n "$K8S_NAMESPACE" -f k8s/
```
