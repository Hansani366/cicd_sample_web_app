# Industry Scoping Document: Getting Started with CI/CD Pipelines (Sample Web App)

| Item | Detail |
| --- | --- |
| Project | Getting Started with CI/CD Pipelines (Sample Web App) |
| Industry | Software delivery (DevOps) for the Cybergate development team |
| Product type | Small task list web app with a GitLab CI/CD pipeline and Docker Hub |
| Stage | Internal training project. It is not a POC and not a product for real users. |
| Users | The intern and the Tech Lead. Demo users who add test tasks. |
| Data handled | Test tasks only. Docker Hub tokens and SSH keys and database passwords in GitLab CI variables. |
| Prepared by | Chanaka Bandara (Tech Lead) |
| Version and date | 1.0 (02-11-2026) |
| Planned period | Week 23 (02-11-2026 to 08-11-2026) |
| Related documents | SRS (`cicd_sample_web_app_requirements.md`) |

The app holds no personal data. So the industry rules here are about the pipeline and the shared server. A pipeline has keys to Docker Hub and to the server. So a weak pipeline is a risk to every app on that server.

The OWASP Top 10 CI/CD Security Risks is an OWASP guide and not a formal standard. So its rules use the "Industry practice" label.

The "SRS" column shows the requirement that covers each rule. "Gap" means that the SRS does not cover it yet.

## 1. Must do

| ID | Rule | Label | Priority | SRS |
| --- | --- | --- | --- | --- |
| ISD-001 | Store Docker Hub tokens and SSH keys and passwords as masked and protected GitLab CI variables. | Industry practice (OWASP Top 10 CI/CD Security Risks) | MUST | FR-039 |
| ISD-002 | Log in to Docker Hub with an access token and not with the account password. | Industry practice | MUST | FR-038 |
| ISD-003 | Give the Docker Hub token read and write rights for this app's repositories only. | Industry practice (OWASP Top 10 CI/CD Security Risks) | MUST | NFR-008 |
| ISD-004 | Keep `.env` files and secrets out of Git and out of Docker images. | Cybergate rule | MUST | FR-020 and FR-025 and NFR-006 |
| ISD-005 | Run real tests that can fail the pipeline. A failed test must stop the build and the push. | Cybergate rule | MUST | FR-033 and NFR-009 |
| ISD-006 | Deploy only from a release tag. Check the health API after each deploy. | Cybergate rule | MUST | FR-040 and FR-042 |
| ISD-007 | Keep a rollback path. Run the deploy job again with an older tag. | Industry practice | MUST | FR-044 |
| ISD-008 | Use the app's own folder and port on the shared test server. | Cybergate rule | MUST | Section 3.6 |
| ISD-009 | Publish only the Nginx port. Keep the backend and the database inside the Docker network. | Industry practice | MUST | FR-026 |
| ISD-010 | Name branches and tags with the Cybergate naming rules. | Cybergate rule | MUST | FR-045 |
| ISD-011 | Pin the version of each base image. For example use `postgres:16` and not `postgres:latest`. | Industry practice (OWASP Top 10 CI/CD Security Risks) | SHOULD | Gap |
| ISD-012 | Protect the main branch and the release tags in GitLab. Only the Tech Lead and the intern can push tags. | Industry practice (OWASP Top 10 CI/CD Security Risks) | SHOULD | FR-046 (tag protection is a Gap) |
| ISD-013 | Use a separate SSH key for the deploy job with access to the app folder only. | Industry practice | SHOULD | Gap |

## 2. Must not do

| ID | Rule | Label | Priority | SRS |
| --- | --- | --- | --- | --- |
| ISD-020 | Do not print secrets in the pipeline job logs. Do not use `set -x` or `echo` on a variable that holds a secret. | Industry practice (OWASP Top 10 CI/CD Security Risks) | MUST NOT | NFR-007 |
| ISD-021 | Do not push an image to Docker Hub when a test fails. | Cybergate rule | MUST NOT | NFR-009 |
| ISD-022 | Do not use real customer data in the app or in the tests. | Law (PDPA) | MUST NOT | Section 1.2 (out of scope) |
| ISD-023 | Do not stop or change other apps on the shared server. Do not run `docker system prune` there. | Cybergate rule | MUST NOT | Section 3.6 (the prune rule is a Gap) |
| ISD-024 | Do not copy pipeline code from a video without understanding it. | Cybergate rule | MUST NOT | Section 3.9.1 |
| ISD-025 | Do not make the Docker Hub repositories public until the Tech Lead checks that the images hold no secrets. | Cybergate rule | MUST NOT | Gap |

## 3. Data rules

- **What we collect and why:** test task titles to show the pipeline works.
- **Where we store it and for how long:** in PostgreSQL in a named Docker volume on the test server. Remove it when the training ends.
- **Who can see it:** anyone who can reach the test server port.
- **What we never store:** secrets in Git or in images or in job logs.

## 4. Laws and standards

| Name | What it means for this project |
| --- | --- |
| Computer Crime Act No. 24 of 2007 (Law) | Use only the test server and the accounts that the Tech Lead gives. Do not scan other servers. |
| Personal Data Protection Act No. 9 of 2022 (Law) | The app uses test data only. So the Act does not apply to the data. It applies if real data is ever added. |
| OWASP Top 10 CI/CD Security Risks (Industry practice) | A check list for secrets and pipeline access and the supply chain of images. |

Check the latest official versions. This list is not legal advice.

## 5. Industry risks to test

| Risk | How QA tests it |
| --- | --- |
| Secret in Git or in an image | Search the repository and run `docker history` on each image. No secret is found (TC-021 and TC-022). |
| Secret in the job logs | Read every job log of a full pipeline. The token shows only as `[MASKED]`. |
| Broken code reaches Docker Hub | Break a test on purpose. The pipeline stops at the test stage. No new image tag is on Docker Hub (TC-016). |
| Bad release goes live | Deploy a tag with a broken health API. The deploy job fails. Roll back with the older tag. |
| Backend open to the internet | Call the backend port from outside the server. The call fails. |
| Clash with other apps | Check `docker ps` on the server after a deploy. Other apps are still running. |

## 6. Out of scope

- Kubernetes and other registries such as Harbor.
- Production hosting and real users.
- Security scans of images. They can be added as a later pipeline stage.

## 7. Scope of this project

This is a training project and not a POC. So the four groups below set the scope of the week.

**Main question of the project:** Can the intern build a pipeline from the start that tests and builds and pushes and deploys an app on a release tag?

| Feature | Group | Reason |
| --- | --- | --- |
| Pipeline with test and build and push and deploy stages | Build | This is the learning goal. |
| Dockerfiles and Docker Compose and Nginx | Build | The pipeline deploys them. |
| Real pytest tests | Build | The CFC Pharmacy test stage was only a placeholder. |
| Task list app | Build | Keep it to one page and one table. |
| Task data | Fake | Use test tasks only. |
| User login and roles | Skip | Not needed for the learning goal. |
| HTTPS with Certbot | Skip | A "Could" requirement. Add it only if time allows. |
| Kubernetes | Skip | Out of scope. |
| Masked and protected CI variables | Always keep | MUST rule ISD-001. |
| No secrets in Git or images or logs | Always keep | MUST rule ISD-004 and MUST NOT rule ISD-020. |
| Own folder and port on the shared server | Always keep | MUST rule ISD-008. |

**Later list (everything in Fake and Skip):**

- [ ] HTTPS with Certbot.
- [ ] An image security scan stage.
- [ ] Use the same pipeline pattern in a real project such as the AI Teacher voice agent.

## 8. Instructions for the AI coding agent

- Read this file before you plan or write any code or pipeline job.
- Check every change against sections 1 and 2.
- If a request breaks a MUST NOT rule then stop and tell the developer.
- If you are not sure a rule applies then ask. Do not guess.
- Explain each pipeline step to the intern. The goal of this project is learning.
- Build only the features in the "Build" group. Ask before you add a feature from the "Skip" group.
- Always follow every rule in the "Always keep" group.
- List the ISD rules that each change touches in the commit or merge request description.

## 9. Release checklist

- [ ] Every MUST rule is done and tested.
- [ ] No MUST NOT rule is broken.
- [ ] Every SHOULD rule that we skipped has a written reason.
- [ ] The rules marked "Gap" are added to the SRS or have a written reason.
- [ ] The later list is up to date.
- [ ] The Tech Lead has reviewed this document.
