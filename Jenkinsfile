pipeline {
    agent any
    stages {
        stage('Checkout') {
            steps { checkout scm }
        }
        stage('Build firmware') {
            steps { sh 'python3 scripts/build.py' }
        }
        stage('Integration tests') {
            steps { sh 'python3 -m unittest tests.test_integration -v' }
        }
        stage('Simulate flash') {
            steps { sh 'python3 scripts/flash_sim.py' }
        }
    }
    post {
        always { archiveArtifacts artifacts: 'build/sensor_node', allowEmptyArchive: true }
    }
}
