pipeline {
    agent any
    options {
        disableConcurrentBuilds()
        timestamps()
        timeout(time: 25, unit: 'MINUTES')
    }
    triggers { githubPush() }
    environment {
        COMPOSE_PROJECT_NAME = 'devops3'
        POSTGRES_PASSWORD = credentials('taskdesk-db-password')
        APP_PORT = '80'
    }
    stages {
        stage('Checkout') {
            steps {
                checkout scm
                script {
                    // The recipient comes from the checked-out commit, never a fixed address.
                    env.COMMIT_EMAIL = sh(script: 'git log -1 --format=%ae', returnStdout: true).trim()
                    if (!(env.COMMIT_EMAIL ==~ /[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}/)) {
                        error('Commit author email is invalid; set a deliverable git author email.')
                    }
                }
            }
        }
        stage('Build') {
            steps { sh 'docker compose build app tests' }
        }
        stage('Deploy') {
            steps { sh 'docker compose up -d --wait db app' }
        }
        stage('Selenium tests - headless Chrome') {
            steps {
                sh 'mkdir -p reports && chmod 777 reports && rm -f reports/results.xml'
                sh 'docker compose --profile test run --rm tests'
            }
        }
    }
    post {
        always {
            junit testResults: 'reports/results.xml', allowEmptyResults: true
            archiveArtifacts artifacts: 'reports/*.xml', allowEmptyArchive: true
            script {
                if (env.COMMIT_EMAIL) {
                    emailext(
                        to: env.COMMIT_EMAIL,
                        subject: "Task Desk: ${currentBuild.currentResult} - build #${env.BUILD_NUMBER}",
                        body: "Build: ${env.BUILD_URL}\nResult: ${currentBuild.currentResult}\nCommit: ${env.GIT_COMMIT}\nTest results: ${env.BUILD_URL}testReport/\nThe JUnit report is attached when available.",
                        attachmentsPattern: 'reports/results.xml'
                    )
                }
            }
            sh 'docker compose --profile test rm -sf tests || true'
        }
    }
}
