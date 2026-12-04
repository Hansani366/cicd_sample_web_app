# Documents

| File | What it is |
| --- | --- |
| [requirements.md](requirements.md) | The SRS (ISO/IEC/IEEE 29148). Requirement IDs `FR-*` and `NFR-*` and test cases `TC-*`. |
| [industry_scope.md](industry_scope.md) | The Industry Scoping Document (ISD). The MUST and MUST NOT rules `ISD-*` and the scope of this project. |
| [how_to_run_and_test.md](how_to_run_and_test.md) | Local run and the automated tests. Which test case each test or step covers. |

## Team guides (copies)

The SRS and the ISD refer to these Cybergate guides. They are copied into `references/` so this repo stands alone.

| File | Used for |
| --- | --- |
| [references/how_to_set_up_self_hosted_gitlab.md](references/how_to_set_up_self_hosted_gitlab.md) | GitLab CE and a GitLab Runner. A sample pipeline. |
| [references/cybergate_best_practices.md](references/cybergate_best_practices.md) | Git branch and tag names (REF-05). Pre-commit hooks and Dependabot. |
| [references/Release_Readiness_Guide.md](references/Release_Readiness_Guide.md) | How to decide if a release is ready (REF-06). |
| [references/Software_Requirements_Document_Guide.md](references/Software_Requirements_Document_Guide.md) | The SRS format. |
| [references/Software_QA_Document_Guide.md](references/Software_QA_Document_Guide.md) | The QA plan format (IEEE 730) and the test document format (ISO/IEC/IEEE 29119-3). |
| [references/agile_scrum_kanban_practices.md](references/agile_scrum_kanban_practices.md) | How the team works in one-week sprints. |

## Differences between the SRS and the code

- **Push stage (FR-036).** The SRS says each push sends the images to Docker Hub. The Docker Hub secrets are protected GitLab CI variables (FR-039). GitLab gives protected variables only to protected branches and tags. So the push stage runs on `main` and on release tags. Other branches still run the test and build stages.
- **Build and push stages (FR-035 and FR-036).** The build job pushes both images to the GitLab Container Registry of this project. The push job pulls them from there and pushes them to Docker Hub. So Docker Hub gets the same images that the build stage built. A saved image file was not used because it is bigger than the default GitLab artifact limit of 100 MB.
- **Rollback (FR-044).** The SRS says "run the deploy job again with an older tag". In GitLab this is the "Rollback" button in Operate > Environments. It runs the deploy job of the older tag again.
- **Learning log (FR-009).** The learning log is the intern's own notes on the videos. It is not part of this repo.
- **ISD gaps.** The code covers ISD-011 (pinned base images) and ISD-013 (a separate deploy key). It also covers the prune rule of ISD-023: the server script removes only this app's old images and never runs `docker system prune`.
