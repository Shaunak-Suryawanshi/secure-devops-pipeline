pipeline {
    agent any
    
    environment {
        DOCKER_IMAGE = 'secure_pipeline_django'
        IMAGE_TAG = "${env.BUILD_NUMBER}"
        KUBECONFIG = credentials('kubeconfig')
    }
    
    stages {
        stage('Checkout') {
            steps {
                checkout scm
                echo 'Code checked out successfully'
            }
        }
        
        stage('Build Docker Image') {
            steps {
                script {
                    echo "Building Docker image ${DOCKER_IMAGE}:${IMAGE_TAG}"
                    sh "docker build -t ${DOCKER_IMAGE}:${IMAGE_TAG} ."
                    sh "docker tag ${DOCKER_IMAGE}:${IMAGE_TAG} ${DOCKER_IMAGE}:latest"
                }
            }
        }
        
        stage('Run Tests') {
            steps {
                script {
                    echo 'Running Django tests'
                    sh """
                        docker run --rm \
                            -e REDIS_HOST=redis \
                            -e REDIS_PORT=6379 \
                            ${DOCKER_IMAGE}:${IMAGE_TAG} \
                            python manage.py test
                    """
                }
            }
        }
        
        stage('Load Image to Minikube') {
            steps {
                script {
                    echo 'Loading Docker image to Minikube'
                    sh "minikube image load ${DOCKER_IMAGE}:${IMAGE_TAG}"
                    sh "minikube image load ${DOCKER_IMAGE}:latest"
                }
            }
        }
        
        stage('Deploy to Kubernetes') {
            steps {
                script {
                    echo 'Deploying to Kubernetes'
                    
                    // Update deployment with new image
                    sh """
                        kubectl set image deployment/django-deployment \
                            django=${DOCKER_IMAGE}:${IMAGE_TAG} \
                            --record=true
                    """
                    
                    // Wait for rollout to complete
                    sh "kubectl rollout status deployment/django-deployment"
                    
                    echo 'Deployment successful'
                }
            }
        }
        
        stage('Verify Deployment') {
            steps {
                script {
                    echo 'Verifying deployment'
                    sh 'kubectl get pods -l app=django'
                    sh 'kubectl get services'
                }
            }
        }
    }
    
    post {
        success {
            echo 'Pipeline completed successfully!'
            // Clean up old images
            sh "docker rmi ${DOCKER_IMAGE}:${IMAGE_TAG} || true"
        }
        failure {
            echo 'Pipeline failed!'
            // Send notification (configure as needed)
        }
        always {
            // Clean up
            cleanWs()
        }
    }
}
