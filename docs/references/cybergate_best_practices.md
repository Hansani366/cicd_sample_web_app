# Cybergate Best Practices

These are the company conventions at Cybergate Services for Git branches, QA releases and Flutter builds. Sections 5 and 6 add two code quality and security practices for every repository: pre-commit hooks and Dependabot. The team has used them since week 10 (03-08-2026).

## 1. Git Branch Naming

### Syntax

```text
<pointed_domain>-v<semantic_version>-<branch_type>-<your_postfix>
```

| Part | Meaning |
| --- | --- |
| `<pointed_domain>` | The domain the app points to |
| `<semantic_version>` | The version number, such as `2.8.1` or `0.x` |
| `<branch_type>` | One of `release`, `pre-release`, `beta` or `alpha` |
| `<your_postfix>` | Your name. You can also use your name with a feature name or any other text. |

### Examples

```text
dev.vnet.life-v0.x-alpha-chanaka
portal-cyberone-lk-v2.8.1-release-chanaka
```

## 2. QA Release Checklist

Follow these steps for every QA release:

- [ ] Update the version number and version code.
- [ ] Create a release build.
- [ ] Rename the APK with the naming convention in [Section 3.3](#33-renaming-flutter-apks).
- [ ] Create a folder in GitLab CDN with the naming convention in [Section 3.2](#32-making-gitlab-cdn-folders).
- [ ] Upload the APK.
- [ ] Write the QA notice and share it with the internal sharing link.
- [ ] Tag the commit you used to create the build.

## 3. Release Naming Conventions

**Keywords:** Git tagging, GitLab CDN folders, renaming Flutter APKs, writing QA notices

This guideline shows the naming conventions for these four tasks:

1. Tagging Git commits
2. Making GitLab CDN folders
3. Renaming Flutter APKs
4. Writing QA notices

### 3.1 Tagging Git Commits

1. Find the commit you want to tag:

   ```bash
   git log
   ```

2. Copy the commit hash.
3. Create the tag:

   ```bash
   git tag -a <tag_name> -m "<tag_name>" <commit_hash>
   ```

   Example:

   ```bash
   git tag -a v1.0.0-alpha.8 -m "v1.0.0-alpha.8" f6700ed53db570369905c0da4f73993eb6ec1a93
   ```

4. Push the tag to the remote repository:

   ```bash
   git push origin <tag_name>
   ```

   Example:

   ```bash
   git push origin v1.0.0-alpha.8
   ```

### 3.2 Making GitLab CDN Folders

```text
v<semantic_version>-<release_type>.<build_number>
```

Example: `v1.0.0-alpha.8`

### 3.3 Renaming Flutter APKs

```text
<pointed_domain>-v<semantic_version>-<release_type>.<build_number>
```

Example: `dev.vnet.life-v1.0.0-alpha.8`

### 3.4 Writing a QA Notice

#### Template

```text
<renamed_app_name_without_the_extension> points to <pointed_domain>/api/v1/ (.apk)
<internal_sharing_link_for_the_apk>

QA Notice
- <feature_1_for_testing>
- <feature_2_for_testing>

Release date: <sharing_date>
Tag name: <version_tag_name>
APK name: <app_name>.apk

@<reviewer_1> @<reviewer_2>
```

#### Example

```text
dev.vnet.life-v1.0.0-alpha.8 points to dev.vnet.life/api/v1/ (.apk)
https://gitlab-cdn-apps-nc.cyber.lk/index.php/f/26515

QA Notice
- All the SIP dialer features with background service
- Fully working push call feature with background service

Release date: 2023/12/27
Tag name: v1.0.0-alpha.8
APK name: dev.vnet.life-v1.0.0-alpha.8.apk

@Amith @Ashan
```

## 4. Building Flutter App Bundles and Release APKs

**Keywords:** version code, version name, `flutter build appbundle`, `flutter build apk`

This section shows how to build a Flutter app bundle for a store release. It also shows how to build a release APK for QA.

### How Flutter sets the version

The version name and version code are in the `pubspec.yaml` file:

```yaml
version: 1.0.0+7
```

When you build an app bundle or a release APK Flutter reads this line as:

| Field | Value |
| --- | --- |
| Version name | `1.0.0` |
| Version code | `7` |

This is how the values reach the Android build:

1. You run a build command.
2. Flutter writes the version name and version code from `pubspec.yaml` into `android/local.properties`.
3. The `android/app/build.gradle` file imports these two properties and uses them.

So you only need to change the version in `pubspec.yaml`. You can change it at any time.

For iOS check the `Info.plist` file and the `CFBundleVersion` key.

### What you should do

1. Update the `version` line in `pubspec.yaml`.
2. Run the build command you need:

   | Output | Command |
   | --- | --- |
   | App bundle (store release) | `flutter build appbundle` |
   | Release APK (QA) | `flutter build apk --split-per-abi` |

### References

- How to get build and version number of Flutter app
- Change Flutter App Version Code And Minimum SDK Version

## 5. Pre-commit Hooks

A pre-commit hook is a check that Git runs before it saves a commit. If a check fails the commit stops. So a secret or a broken file never reaches the repository. The team uses the `pre-commit` tool to manage the hooks.

### What every repository has

Each repository has a `.pre-commit-config.yaml` file at its root. It runs these checks on the staged files:

| Hook | What it checks |
| --- | --- |
| File checks (pre-commit-hooks) | Large files and merge conflict markers. Broken YAML and JSON and TOML files. Private keys. Trailing spaces and the last line of each file. |
| gitleaks | Secrets such as API keys and tokens and passwords |
| Ruff (`ruff check`) | Python errors such as undefined names and unused imports. The settings are in `ruff.toml`. |
| ESLint | React and TypeScript errors (only in projects with ESLint) |

### How to use it

1. Install the hooks once after you clone the repository:

   ```bash
   uvx pre-commit install
   ```

2. Commit as usual. The hooks run by themselves.
3. If a hook changes a file (for example it removes trailing spaces) stage the file again and commit.
4. Check every file by hand before a release:

   ```bash
   uvx pre-commit run --all-files
   ```

### Rules

- Never skip the hooks with `git commit --no-verify`.
- Keep secrets in `.env` files and in masked GitLab CI variables. Commit only a `sample.env` file with placeholder values.
- Never commit call logs or Docker logs. They can hold access tokens and phone numbers.
- If a secret reaches Git, change the secret first. Then remove the file from the whole history with `git filter-repo` and push the clean history. Tell the team because everyone must clone the repository again.
- Update the hook versions with `uvx pre-commit autoupdate` and commit the change.

## 6. Dependabot

Dependabot checks the packages and Docker images of a project. When a new version or a security fix is out it opens a merge request with the update. So the team does not miss security fixes.

### GitLab (company repositories)

GitLab has no built-in Dependabot. The team runs the open-source tool **dependabot-gitlab** in a scheduled GitLab CI job.

| File | Purpose |
| --- | --- |
| `.gitlab/dependabot.yml` | The package folders to check. It uses the same format as the GitHub file. Each folder has its own entry. |
| `.gitlab/dependabot-ci.yml` | The CI jobs that run the tool. `.gitlab-ci.yml` includes this file. |

Set it up once in each GitLab project:

1. Create a project access token with the Developer role and the `api` and `read_repository` scopes.
2. Add it as the masked CI/CD variable `DEPENDABOT_GITLAB_TOKEN`.
3. Add a weekly pipeline schedule on `main` with the variable `DEPENDABOT=true`. The team uses Monday 06:00 in the Asia/Colombo time zone.

### GitHub (personal copies)

GitHub runs Dependabot by itself. Add `.github/dependabot.yml` with the same entries and a weekly schedule.

### Rules

- Check every package folder: Python (`uv` or `pip`) and npm and the Dockerfiles and `docker-compose.yml`.
- Group minor and patch updates into one merge request a week. Major updates come one by one because they can break the code.
- Treat a Dependabot merge request like any other card. The tests must pass and another team member reviews it.
- Never build or deploy a Dependabot branch. The pipeline rules must skip branches that start with `dependabot` and the weekly Dependabot schedule. Only merged code reaches the server.
- Keep the GitLab and GitHub files in step when you add a package folder or a Dockerfile.
