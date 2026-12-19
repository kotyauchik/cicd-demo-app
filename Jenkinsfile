pipeline {
    agent any

    parameters {
        string(name: 'REPO_URL', defaultValue: 'https://github.com/kotyauchik/cicd-demo-app.git', description: 'Git repository URL')
        string(name: 'GIT_BRANCH', defaultValue: 'master', description: 'Branch to build')
        booleanParam(name: 'RUN_TESTS', defaultValue: true, description: 'Run unit tests')
        booleanParam(name: 'DEPLOY', defaultValue: false, description: 'Deploy locally via Ansible')
        string(name: 'APP_PORT', defaultValue: '18080', description: 'Host port for the app (1024-65535)')
    }

    environment {
        ANSIBLE_PLAYBOOK = '/var/lib/jenkins/.local/bin/ansible-playbook'
        APP_NAME = 'student-app'
        PATH = "/var/lib/jenkins/.local/bin:/usr/local/bin:/usr/bin:/bin"
    }

    stages {
        stage('Checkout') {
            steps {
                script {
                    if (!params.REPO_URL?.trim()) {
                        error "REPO_URL is empty"
                    }
                    if (!params.GIT_BRANCH?.trim()) {
                        error "GIT_BRANCH is empty"
                    }
                }
                git url: params.REPO_URL, branch: params.GIT_BRANCH
                script {
                    env.COMMIT_SHA = sh(returnStdout: true, script: 'git rev-parse HEAD').trim()
                    env.SHORT_SHA = sh(returnStdout: true, script: 'git rev-parse --short HEAD').trim()
                    echo "Branch: ${params.GIT_BRANCH}"
                    echo "Commit SHA: ${env.COMMIT_SHA}"
                    echo "Build number: ${env.BUILD_NUMBER}"
                }
            }
        }

        stage('Validate') {
            steps {
                script {
                    // required files
                    def required = ['README.md', 'requirements.txt', 'src', 'tests', 'Dockerfile', '.dockerignore', 'Jenkinsfile', 'ansible/deploy.yml']
                    def missing = required.findAll { !fileExists(it) }
                    if (missing) {
                        error "Missing required files: ${missing.join(', ')}"
                    }

                    // port validation
                    def portStr = params.APP_PORT?.trim()
                    if (!portStr?.isInteger()) {
                        error "APP_PORT must be an integer, got: '${portStr}'"
                    }
                    def port = portStr.toInteger()
                    if (port < 1024 || port > 65535) {
                        error "APP_PORT must be in range 1024-65535, got: ${port}"
                    }

                    // forbid DEPLOY without tests
                    if (params.DEPLOY && !params.RUN_TESTS) {
                        error "DEPLOY=true requires RUN_TESTS=true. Refusing to deploy without tests."
                    }
                }
            }
        }

        stage('Lint') {
            steps {
                sh 'flake8 src tests'
            }
        }

        stage('Test') {
            when { expression { params.RUN_TESTS } }
            steps {
                sh 'coverage run -m unittest discover -s tests -v'
                sh 'coverage xml -o coverage.xml'
            }
        }

        stage('Build Image') {
            steps {
                script {
                    env.IMAGE_TAG = "${env.APP_NAME}:${env.BUILD_NUMBER}-${env.SHORT_SHA}"
                    sh "docker build -t ${env.IMAGE_TAG} ."
                    writeFile file: 'build-info.txt', text: """BUILD_NUMBER=${env.BUILD_NUMBER}
COMMIT_SHA=${env.COMMIT_SHA}
BRANCH=${params.GIT_BRANCH}
IMAGE=${env.IMAGE_TAG}
PORT=${params.APP_PORT}
"""
                    echo "Built image: ${env.IMAGE_TAG}"
                }
            }
        }

        stage('Deploy') {
            when { expression { params.DEPLOY } }
            steps {
                script {
                    sh """${env.ANSIBLE_PLAYBOOK} ansible/deploy.yml -e "image=${env.IMAGE_TAG}" -e "app_host_port=${params.APP_PORT}" """
                }
            }
        }

        stage('Verify') {
            when { expression { params.DEPLOY } }
            steps {
                sh """curl --fail --silent --show-error http://127.0.0.1:${params.APP_PORT}/health"""
            }
        }
    }

    post {
        always {
            archiveArtifacts artifacts: 'build-info.txt,coverage.xml', allowEmptyArchive: true, fingerprint: true
        }
        success {
            echo "Pipeline SUCCESS for build #${env.BUILD_NUMBER}"
        }
        failure {
            echo "Pipeline FAILURE for build #${env.BUILD_NUMBER}"
        }
    }
}
