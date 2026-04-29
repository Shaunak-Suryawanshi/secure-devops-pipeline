# Jenkins CI/CD Setup Guide

## Overview

Jenkins has been deployed in Kubernetes for CI/CD automation. This guide explains the setup and how to use it.

## Jenkins Architecture

**Jenkins Components**:
- **Jenkins Deployment**: Runs Jenkins server in Kubernetes
- **Jenkins Service**: Exposes Jenkins via LoadBalancer
- **Jenkins PVC**: Persistent storage for Jenkins configuration and jobs

**Pipeline Stages**:
1. **Checkout**: Pull code from repository
2. **Build**: Create Docker image
3. **Test**: Run Django tests
4. **Load Image**: Load image to Minikube
5. **Deploy**: Update Kubernetes deployment
6. **Verify**: Check deployment status

## Accessing Jenkins

Jenkins is running in Kubernetes. To access it:

```bash
# Get Jenkins service URL
wsl bash -c "minikube service jenkins-service --url"
```

Or access via NodePort:
```bash
wsl bash -c "kubectl get service jenkins-service"
```

## Initial Setup

Since we disabled the setup wizard, you'll need to:

1. **Access Jenkins UI** using the URL from above
2. **Create admin user** (first time access)
3. **Install required plugins**:
   - Docker Pipeline
   - Kubernetes CLI
   - Git
   - Pipeline

## Configuring Jenkins

### 1. Configure Tools

Go to **Manage Jenkins → Global Tool Configuration**:

- **Docker**: Install Docker plugin and configure Docker path
- **kubectl**: Install Kubernetes CLI plugin

### 2. Configure Credentials

Go to **Manage Jenkins → Credentials**:

Add credentials for:
- **kubeconfig**: Kubernetes configuration file
- **Docker Hub**: If pushing to registry (optional)

### 3. Create Pipeline Job

1. Click **New Item**
2. Enter job name (e.g., `secure-pipeline`)
3. Select **Pipeline**
4. Click **OK**

### 4. Configure Pipeline

In the job configuration:
- **Definition**: Pipeline script from SCM
- **SCM**: Git
- **Repository URL**: Your Git repository URL
- **Script Path**: `Jenkinsfile`

## Using the Deployment Script

For quick testing without full Jenkins setup, use the provided `deploy.sh` script:

```bash
# Make script executable (Linux/Mac)
chmod +x deploy.sh

# Run deployment
./deploy.sh
```

Or on Windows with WSL:
```bash
wsl bash deploy.sh
```

## Jenkinsfile Explanation

The `Jenkinsfile` defines the pipeline:

```groovy
pipeline {
    agent any  // Run on any available agent
    
    environment {
        DOCKER_IMAGE = 'secure_pipeline_django'
        IMAGE_TAG = "${env.BUILD_NUMBER}"  // Use build number as tag
    }
    
    stages {
        stage('Checkout') {
            // Pull code from repository
        }
        
        stage('Build Docker Image') {
            // Build Docker image with tag
        }
        
        stage('Run Tests') {
            // Run Django tests in container
        }
        
        stage('Load Image to Minikube') {
            // Load image to Minikube registry
        }
        
        stage('Deploy to Kubernetes') {
            // Update Kubernetes deployment
        }
        
        stage('Verify Deployment') {
            // Check pod and service status
        }
    }
}
```

## Automated Deployment

When code is pushed to the repository:
1. Jenkins triggers the pipeline
2. Builds new Docker image
3. Runs tests
4. Deploys to Kubernetes
5. Updates deployment with rolling update

## Manual Deployment with Script

The `deploy.sh` script provides a simplified CI/CD process:

```bash
# Run the script
wsl bash deploy.sh
```

This will:
1. Build Docker image
2. Run migrations (as test)
3. Load image to Minikube
4. Update Kubernetes deployment
5. Verify deployment

## Monitoring Deployment

Check deployment status:
```bash
wsl bash -c "kubectl get pods -l app=django"
wsl bash -c "kubectl rollout status deployment/django-deployment"
```

View deployment history:
```bash
wsl bash -c "kubectl rollout history deployment/django-deployment"
```

## Rolling Back

If a deployment fails:
```bash
# Rollback to previous version
wsl bash -c "kubectl rollout undo deployment/django-deployment"

# Rollback to specific revision
wsl bash -c "kubectl rollout undo deployment/django-deployment --to-revision=2"
```

## Troubleshooting

**Jenkins pod not starting**:
```bash
wsl bash -c "kubectl logs jenkins-deployment-<pod-name>"
```

**Pipeline fails at build stage**:
- Check Docker is installed on Jenkins agent
- Verify Docker daemon is running

**Pipeline fails at deploy stage**:
- Check kubectl is configured
- Verify kubeconfig credentials
- Check Jenkins has RBAC permissions

**Image not found in Minikube**:
```bash
wsl bash -c "minikube image ls"
```

## Best Practices

1. **Use semantic versioning** for image tags
2. **Run comprehensive tests** before deployment
3. **Use environment variables** for configuration
4. **Implement health checks** in Kubernetes
5. **Monitor pod logs** after deployment
6. **Keep Jenkins plugins updated**
7. **Use credentials store** for sensitive data
8. **Implement rollback strategy** for failed deployments

## Next Steps

After Jenkins is configured:
- Connect to Git repository
- Set up webhooks for automatic triggers
- Configure notification (email, Slack)
- Add more test stages (security scans, linting)
- Implement canary deployments
- Add monitoring and alerting
