pipeline {
  agent any
  stages {
    stage('Install') {
      steps {
        sh '''
          rm -f risk_comment.md risk_level.txt quarantine.txt
          python3 -m venv --clear .venv
          . .venv/bin/activate
          pip install --default-timeout=120 --retries 10 -r requirements.txt
        '''
      }
    }
    stage('Risk Score') {
      steps {
        sh '''
          . .venv/bin/activate
          git fetch --no-tags origin +main:refs/remotes/origin/main
          python ml/generate_history.py
          python ml/train.py
          python ml/predict_risk.py origin/main
          python ml/flaky.py
        '''
        script { env.RISK = readFile('risk_level.txt').trim() }
      }
    }
    stage('Lint and Test') {
      parallel {
        stage('Lint') {
          steps {
            sh '. .venv/bin/activate && flake8 app tests --max-line-length 100'
          }
        }
        stage('Test') {
          steps {
            sh '''
              . .venv/bin/activate
              if [ "$RISK" = "LOW" ]; then
                python -m pytest tests -m core -v
              else
                python -m pytest tests -v
              fi
            '''
          }
        }
      }
    }
    stage('Performance Gate') {
      when { expression { env.CHANGE_ID != null } }
      steps {
        sh '''
          . .venv/bin/activate
          git checkout origin/main -- app
          python -m perf.measure perf/baseline.json
          git checkout HEAD -- app
          python -m perf.measure perf/current.json
          python perf/perf_gate.py
        '''
      }
    }
  }
  post {
    always {
      archiveArtifacts artifacts: 'risk_comment.md, quarantine.txt', allowEmptyArchive: true
    }
    failure {
      sh '''
        echo "--- Risk report ---"
        cat risk_comment.md || echo "no risk report"
        echo "--- Quarantine list ---"
        cat quarantine.txt || echo "no quarantine list"
      '''
    }
  }
}