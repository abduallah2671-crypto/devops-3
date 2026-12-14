# EC2 pipeline setup

- Application: http://16.179.58.206/
- Jenkins: http://16.179.58.206:8080/job/devops-3/
- Webhook endpoint: http://16.179.58.206:8080/github-webhook/
- Sender address: abduallah2671@gmail.com

Jenkins runs in a dedicated container named `devops3-jenkins`. Its persistent
home is `/home/ubuntu/devops3-jenkins-home`. It has one executor, administrator
authentication, and a webhook signature secret. Database and Gmail credentials
are stored in Jenkins and are excluded from this repository.

The Pipeline job reads `Jenkinsfile` from the `main` branch. A GitHub push starts
the job, builds the Docker images, starts the application and database, runs all
18 headless Google Chrome tests, publishes JUnit results, and emails the commit
author. The author needs a deliverable email address in the commit metadata.

The application is intentionally stopped before instructor evaluation. Jenkins
stays running so that a later push can bring it up again.

To stop the application without deleting its PostgreSQL data, use the job's
working directory on the EC2 host and provide the database credential through
the environment:

```sh
cd /home/ubuntu/devops3-jenkins-home/workspace/devops-3
COMPOSE_PROJECT_NAME=devops3 docker compose down
```

The compose file requires `POSTGRES_PASSWORD` even for `down`; use the existing
protected credential from the host configuration rather than creating a new
password. Do not print credentials or commit `.env` files.

For a manual run, sign in to Jenkins and choose **Build Now** on the `devops-3`
job. For the assignment's automation check, push a commit to `main` instead.
