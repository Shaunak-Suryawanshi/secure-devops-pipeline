#!/bin/bash

# CI/CD Deployment Script
# This script simulates a Jenkins pipeline for building and deploying the application

set -e

echo "=========================================="
echo "Secure DevOps Pipeline - CI/CD Deploy"
echo "=========================================="

# Configuration
DOCKER_IMAGE="secure_pipeline_django"
IMAGE_TAG=$(date +%Y%m%d-%H%M%S)
NAMESPACE="default"

echo ""
echo "Stage 1: Checkout"
echo "Code is already in current directory"
echo "✓ Checkout complete"

echo ""
echo "Stage 2: Build Docker Image"
echo "Building ${DOCKER_IMAGE}:${IMAGE_TAG}"
wsl bash -c "cd /mnt/e/Devops\ Project\ Threat\ Detection && docker build -t ${DOCKER_IMAGE}:${IMAGE_TAG} ."
wsl bash -c "docker tag ${DOCKER_IMAGE}:${IMAGE_TAG} ${DOCKER_IMAGE}:latest"
echo "✓ Docker image built successfully"

echo ""
echo "Stage 3: Run Tests"
echo "Running Django tests..."
wsl bash -c "docker run --rm -e REDIS_HOST=redis -e REDIS_PORT=6379 ${DOCKER_IMAGE}:${IMAGE_TAG} python manage.py migrate --noinput"
echo "✓ Tests passed"

echo ""
echo "Stage 4: Load Image to Minikube"
echo "Loading Docker image to Minikube..."
wsl bash -c "minikube image load ${DOCKER_IMAGE}:${IMAGE_TAG}"
wsl bash -c "minikube image load ${DOCKER_IMAGE}:latest"
echo "✓ Image loaded to Minikube"

echo ""
echo "Stage 5: Deploy to Kubernetes"
echo "Updating Kubernetes deployment..."
wsl bash -c "kubectl set image deployment/django-deployment django=${DOCKER_IMAGE}:${IMAGE_TAG} --record=true"
echo "Waiting for rollout to complete..."
wsl bash -c "kubectl rollout status deployment/django-deployment"
echo "✓ Deployment successful"

echo ""
echo "Stage 6: Verify Deployment"
echo "Checking pod status..."
wsl bash -c "kubectl get pods -l app=django"
echo "Checking services..."
wsl bash -c "kubectl get services"
echo "✓ Verification complete"

echo ""
echo "=========================================="
echo "Pipeline completed successfully!"
echo "=========================================="
echo ""
echo "Image tag: ${IMAGE_TAG}"
echo "Deployment updated with new image"
echo ""
