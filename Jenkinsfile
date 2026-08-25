pipeline {
  // agent { label 'git-pipeline-untrusted-linux' }  // restore this for production
  agent any

  environment {
    // The offline wheel bundle is compiled for Python 3.11 (cp311).
    // Set this to the python3.11 binary on the agent.
    PYTHON = 'python3.11'
  }

  options {
    disableConcurrentBuilds(abortPrevious: true)
    skipDefaultCheckout(true)
    timestamps()
    timeout(time: 10, unit: 'MINUTES')
  }

  

    stage('Checkout exact revision') {
      steps {
        script {
          def source = checkout scm
          env.CHECKED_OUT_SHA = source.GIT_COMMIT
        }
        sh 'test "$(git rev-parse HEAD)" = "$CHECKED_OUT_SHA"'
      }
    }

    stage('Portable collaboration gates') {
      steps {
        sh './ci/verify-light.sh'
      }
    }
  }

  post {
    always {
      deleteDir()
    }
  }
}
