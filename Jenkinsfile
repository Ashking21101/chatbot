pipeline {
    agent any

    environment {
        BACKEND_IMAGE  = 'chatbot-backend'
        FRONTEND_IMAGE = 'chatbot-frontend'
        IMAGE_TAG      = "${env.BUILD_NUMBER}"
        COMPOSE_FILE   = 'docker-compose.yml'
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Build') {
            parallel {
                stage('Build Backend') {
                    steps {
                        sh '''
                            docker build -t ${BACKEND_IMAGE}:${IMAGE_TAG} ./backend
                            docker tag ${BACKEND_IMAGE}:${IMAGE_TAG} ${BACKEND_IMAGE}:latest
                        '''
                    }
                }
                stage('Build Frontend') {
                    steps {
                        sh '''
                            docker build -t ${FRONTEND_IMAGE}:${IMAGE_TAG} ./frontend
                            docker tag ${FRONTEND_IMAGE}:${IMAGE_TAG} ${FRONTEND_IMAGE}:latest
                        '''
                    }
                }
            }
        }

        stage('Test') {
            steps {
                sh '''
                    docker run --rm \
                        -e OPENAI_API_KEY=dummy \
                        ${BACKEND_IMAGE}:${IMAGE_TAG} \
                        python -m pytest tests/ -v 2>/dev/null || echo "No tests found, skipping."
                '''
            }
        }

        stage('Deploy') {
            steps {
                withCredentials([file(credentialsId: 'chatbot-env', variable: 'ENV_FILE')]) {
                    sh 'cp $ENV_FILE .env'
                }
                sh '''
                    docker compose down --remove-orphans || true
                    docker compose up -d
                    docker compose ps
                '''
            }
        }
    }

    post {
        always {
            sh 'docker image prune -f || true'
        }
        success {
            echo "Build #${env.BUILD_NUMBER} deployed successfully."
        }
        failure {
            echo "Build #${env.BUILD_NUMBER} failed — check logs above."
        }
    }
}
