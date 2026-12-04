# How to Set Up a Self-Hosted GitLab for CI/CD and Agile Scrum

This guide sets up GitLab Community Edition (CE) on one Linux server with Docker. It suits a small team.

## 1. Prepare the server

- Ubuntu 22.04 or 24.04 LTS.
- At least 4 vCPU and 8 GB RAM. GitLab alone uses about 4 GB.
- 50 GB disk or more for repos and the registry.
- A domain name such as `gitlab.example.com` that points to the server.
- Open ports 80, 443 and 2222 (for Git over SSH).
- Install Docker Engine and the Docker Compose plugin.

## 2. Run GitLab CE with Docker Compose

Create `/srv/gitlab/docker-compose.yml`:

```yaml
services:
  gitlab:
    image: gitlab/gitlab-ce:latest
    container_name: gitlab
    restart: always
    hostname: gitlab.example.com
    environment:
      GITLAB_OMNIBUS_CONFIG: |
        external_url 'https://gitlab.example.com'
        gitlab_rails['gitlab_shell_ssh_port'] = 2222
        letsencrypt['enable'] = true
        registry_external_url 'https://registry.example.com'
    ports:
      - "80:80"
      - "443:443"
      - "2222:22"
    volumes:
      - ./config:/etc/gitlab
      - ./logs:/var/log/gitlab
      - ./data:/var/opt/gitlab
    shm_size: "256m"

  gitlab-runner:
    image: gitlab/gitlab-runner:latest
    container_name: gitlab-runner
    restart: always
    volumes:
      - ./runner:/etc/gitlab-runner
      - /var/run/docker.sock:/var/run/docker.sock
```

Then start it:

```bash
cd /srv/gitlab
docker compose up -d
docker logs -f gitlab        # first start takes 3-5 minutes
docker exec -it gitlab cat /etc/gitlab/initial_root_password
```

Log in as `root` with that password. Change it at once. The file is deleted after 24 hours.

## 3. Secure the instance

In **Admin Area > Settings > General**:

- Turn off public sign-up. Create user accounts yourself.
- Ask every user to turn on two-factor authentication.
- Set the default project visibility to **Private**.

Also set up backups. Run this with cron every night:

```bash
docker exec gitlab gitlab-backup create
```

Copy `config/gitlab-secrets.json` and `config/gitlab.rb` to a safe place too. A backup cannot be restored without them.

## 4. Register a runner for CI/CD

1. Go to **Admin Area > CI/CD > Runners > New instance runner**.
2. Add a tag such as `docker`. Click **Create runner**.
3. Copy the token. It starts with `glrt-`.
4. Register the runner:

```bash
docker exec -it gitlab-runner gitlab-runner register \
  --non-interactive \
  --url "https://gitlab.example.com" \
  --token "glrt-XXXXXXXX" \
  --executor "docker" \
  --docker-image "alpine:latest" \
  --docker-privileged
```

The runner should show a green dot on the Runners page. The `--docker-privileged` flag lets jobs build Docker images with Docker-in-Docker.

## 5. Add a pipeline to a project

Put a `.gitlab-ci.yml` file in the repo root. This example tests and builds and deploys on a release tag:

```yaml
stages: [test, build, deploy]

test:
  stage: test
  image: python:3.12
  script:
    - pip install -r requirements.txt
    - pytest

build:
  stage: build
  image: docker:27
  services: [docker:27-dind]
  script:
    - docker login -u "$CI_REGISTRY_USER" -p "$CI_REGISTRY_PASSWORD" "$CI_REGISTRY"
    - docker build -t "$CI_REGISTRY_IMAGE:$CI_COMMIT_SHORT_SHA" .
    - docker push "$CI_REGISTRY_IMAGE:$CI_COMMIT_SHORT_SHA"

deploy:
  stage: deploy
  script:
    - echo "Deploy to the server here (for example over SSH)"
  rules:
    - if: $CI_COMMIT_TAG
  environment: production
```

Store secrets such as SSH keys in **Settings > CI/CD > Variables**. Mark them as Masked and Protected.

## 6. Set up Agile Scrum in GitLab

GitLab CE (the free tier) covers the basics. Use these features:

| Scrum need | GitLab CE feature |
| --- | --- |
| Product backlog | Issues in the project or group |
| Sprint | A **Milestone** with a start and due date (one week per sprint) |
| User story or task | An issue with a label such as `type::story` or `type::bug` |
| Kanban board | **Plan > Issue boards** with one list per label |
| Board columns | Labels such as `To Do`, `In Progress`, `Code Review`, `QA` and `Done` |
| Story points | Put them in a label such as `points::3` (weights need a paid tier) |
| Definition of Ready and Definition of Done | Issue templates and merge request templates with checklists |
| Code review | Merge requests with approval rules |

Steps:

1. Create a **group** for the team. Put all projects inside it.
2. Create the labels at group level. Every project can then share them.
3. Create a **group issue board**. Add one list per workflow label.
4. Create a milestone for each sprint. Filter the board by the current milestone.
5. Add issue templates in `.gitlab/issue_templates/Story.md`. Include the Definition of Ready checklist.
6. Add a merge request template in `.gitlab/merge_request_templates/Default.md`. Include the Definition of Done checklist.
7. Link each merge request to its issue. Write `Closes #12` in the description. The issue closes when the merge request is merged.

### What needs a paid tier

Some Agile features are in GitLab Premium only. These include:

- iterations and iteration cadences
- burndown and burnup charts
- issue weights
- WIP limits on board lists
- scoped labels that allow only one value at a time

On CE you can work around them:

- Use milestones in place of iterations.
- Agree on a WIP limit as a team rule. Check it in the Daily Scrum.
- Count story points from the labels at the sprint review.

## 7. Run the Scrum ceremonies

| Ceremony | What to do in GitLab |
| --- | --- |
| Sprint Planning | Move issues from the backlog into the sprint milestone. |
| Daily Scrum | Open the board and walk through each column. |
| Sprint Review | Demo the merged work. Show the closed issues in the milestone. |
| Retrospective | Record the actions in a wiki page or an issue. |

## Related guides

- [Agile, Scrum and Kanban practices](../guidelines/agile_scrum_kanban_practices.md): the team's Scrumban way of working.
- [Cybergate best practices](../guidelines/cybergate_best_practices.md): branch names and tags and the QA release checklist.
