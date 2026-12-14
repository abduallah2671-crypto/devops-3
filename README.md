# Task Desk - DevOps Assignment 3

Flask task manager with a PostgreSQL database server, Docker Compose deployment,
18 Selenium tests using headless Google Chrome,
and a Jenkins pipeline triggered by GitHub pushes.

## Source

- Application: [app.py](app.py), [index.html](index.html)
- Automated tests: [test_tasks.py](test_tasks.py)
- Pipeline: [Jenkinsfile](Jenkinsfile)
- Deployment: [compose.yaml](compose.yaml)

## Run on Ubuntu

Install Docker Engine and Docker Compose v2. Then:

```sh
git clone https://github.com/abduallah2671-crypto/devops-3.git
cd devops-3
cp .env.example .env
# Set a strong, URL-safe POSTGRES_PASSWORD in .env before starting.
chmod 600 .env
docker compose up -d --build --wait db app
```

Open `http://16.179.58.206/` when deployed. EC2 inbound TCP 80 must be allowed.
PostgreSQL is internal to the Docker network; its port is not published.
The database uses a persistent named volume. `docker compose down` preserves data.
This is a public coursework demo: do not store personal or sensitive tasks.

## Run all browser tests in Docker

```sh
mkdir -p reports && chmod 777 reports
docker compose --profile test build tests
docker compose --profile test run --rm tests
```

The test image installs Google Chrome from Google's official distribution and
pre-fetches its matching ChromeDriver with Selenium Manager during the build.
Tests use Selenium's Chrome driver with `--headless=new`.
JUnit results are written to `reports/results.xml`. Each data-writing test uses
a unique prefix and cleans up only its own records. Test cases cover:

1. Page title
2. Page heading
3. Creating a task
4. Persistence after refresh
5. Completing a task
6. Reopening a task
7. Editing a task
8. Deleting a task
9. Search matches
10. Search with no matches
11. Active status filter
12. Completed status filter
13. Empty input validation
14. Whitespace input validation
15. Maximum-length title
16. HTML escaping
17. Whitespace trimming
18. Filtered task count

## Configure Jenkins on EC2

1. Install Jenkins LTS with a supported Java runtime, Git, Docker Engine, and
   Docker Compose v2. The Jenkins agent must be able to use the Docker daemon.
   This gives the agent host-level privileges; use a dedicated coursework host.
2. Install Pipeline, Git, GitHub, JUnit, Credentials Binding, Timestamper,
   and Email Extension plugins.
3. Add a **Secret text** credential with ID `taskdesk-db-password`, containing
   a long URL-safe random database password. Keep the same value across builds.
4. Under **Manage Jenkins > System > Extended E-mail Notification**, set
   SMTP server `smtp.gmail.com`, port `587`, TLS enabled, SMTP authentication
   using `abduallah2671@gmail.com` and its Gmail app password. Store the password
   in Jenkins credentials, never in this repository. Set the system admin address
   and default sender to `abduallah2671@gmail.com`.
5. Create a **Pipeline** job named `devops-3`. Choose **Pipeline script from SCM**,
   Git, repository `https://github.com/abduallah2671-crypto/devops-3.git`,
   branch `*/main`, script path `Jenkinsfile`.
6. Under the GitHub repository's **Settings > Webhooks**, add
   `http://16.179.58.206:8080/github-webhook/` (or your actual HTTPS Jenkins URL),
   content type `application/json`, and select push events. Configure matching
   webhook secrets in GitHub and Jenkins where supported. Allow inbound TCP 8080
   for GitHub webhook delivery; keep Jenkins authentication enabled.
7. Run the job once to register its `githubPush()` trigger, then verify a new
   push triggers it automatically. Each stage checks out code, builds containers,
   starts the database/application, and executes the browser test container.
8. Jenkins publishes JUnit results and emails `git log -1 --format=%ae`, with the
   XML attached. Set a real deliverable author email in Git; GitHub noreply
   addresses cannot receive the results. A configured sender is fixed; the
   recipient is derived from each commit.

The pipeline keeps the app running after a build. Before instructor evaluation,
stop it on the Jenkins agent with the same project name:

```sh
COMPOSE_PROJECT_NAME=devops3 docker compose down
```

When using this command outside Jenkins, provide the same database password via
`.env` or the environment. Leave Jenkins running so the instructor's push can
start the deployment. Do not use `down -v` unless you intend to erase the data.

## Submission checklist

- Application URL: `http://16.179.58.206/` (only live after deployment).
- Application source: `https://github.com/abduallah2671-crypto/devops-3/blob/main/app.py`
- Test source: `https://github.com/abduallah2671-crypto/devops-3/blob/main/test_tasks.py`
- Sender: `abduallah2671@gmail.com`.
- Invite the instructor as a collaborator when authorized.
- Capture actual Jenkins, Selenium, webhook-delivery, and received-email evidence
  for the report. A source-code upload alone does not verify these integrations.
- Leave the application down initially for evaluation.

Reference documentation:
[Jenkins pipelines](https://www.jenkins.io/doc/book/pipeline/syntax/),
[Email Extension](https://www.jenkins.io/doc/pipeline/steps/email-ext/),
[Selenium](https://www.selenium.dev/documentation/).
