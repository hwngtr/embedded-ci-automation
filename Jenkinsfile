pipeline {
    agent any

    options {
        timeout(time: 5, unit: 'MINUTES')
        timestamps()
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }
        stage('Build & Package') {
            steps {
                sh 'python3 scripts/build.py'
            }
        }
        stage('Integration Tests') {
            steps {
                sh 'python3 tests/test_integration.py'
            }
        }
        stage('Flash & Verify') {
            steps {
                sh 'python3 scripts/flash.py'
            }
        }
    }

    post {
        always {
            junit allowEmptyResults: true, testResults: 'build/test-results.xml'
            archiveArtifacts artifacts: 'build/sensor_node, build/manifest.json',
                             fingerprint: true,
                             allowEmptyArchive: true
        }
    }
}
