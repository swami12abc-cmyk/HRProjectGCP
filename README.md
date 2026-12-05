# HR Agentic CI/CD GCP Practice Lab

A hands-on learning project for Git, GitHub, GitHub Actions and Google Cloud. The API is deliberately small; the learning focus is the full software delivery lifecycle.

## Architecture

Developer (VS Code) -> Git branches/commits -> GitHub -> GitHub Actions
-> automated tests -> Google Cloud Build (remote image build)
-> Artifact Registry -> Cloud Run -> health check -> GCS release manifest.

**No Docker Desktop is required.** The workflow uses Google Cloud Build to build the Dockerfile remotely. A Dockerfile is still required as the build recipe.

## 0. Prerequisites

Install:
- Git for Windows
- Python 3.12
- VS Code
- Google Cloud CLI (`gcloud`)

You do not need Docker Desktop.

Check:
```powershell
git --version
py --version
gcloud --version
```

## 1. Run locally

Open this folder in VS Code, then Terminal > New Terminal:
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
pytest -v
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000/docs and http://127.0.0.1:8000/health.
If PowerShell blocks activation, use:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## 2. Git from scratch

Configure your identity (use the name/email associated with your GitHub account):
```powershell
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
git init
git add .
git commit -m "chore: initial HR agentic lab"
git branch -M main
git status
git log --oneline
```

Create a GitHub repository named `hr-agentic-cicd-gcp-lab` (empty; do not initialize with README). Then connect it:
```powershell
git remote add origin https://github.com/YOUR-USERNAME/hr-agentic-cicd-gcp-lab.git
git remote -v
git push -u origin main
```
Replace YOUR-USERNAME. Authenticate through Git Credential Manager/browser; never paste a token into source files.

## 3. Branch practice

Create develop:
```powershell
git switch -c develop
git push -u origin develop
```
Create a feature branch:
```powershell
git switch -c feature/add-case-priority
```
Make a small code or README edit, then:
```powershell
git status
git diff
git add .
git commit -m "feat: document case priority"
git push -u origin feature/add-case-priority
```
On GitHub, open a Pull Request from feature/add-case-priority into develop. Review it, merge it, then:
```powershell
git switch develop
git pull
git branch -d feature/add-case-priority
```

Other useful practice:
```powershell
git stash
git stash list
git stash pop
git fetch origin
git diff main..develop
git show HEAD
git revert HEAD
```
Use `git revert` for a safe undo of a pushed commit. Avoid `git reset --hard` on shared branches.

## 4. GitHub Actions CI

The `.github/workflows/ci.yml` workflow runs tests on pull requests and pushes. Push your branch and inspect GitHub > Actions.

## 5. GCP resources (cost and permissions)

Create/use a dedicated GCP project with billing enabled. Cloud Build, Artifact Registry, Cloud Run, Cloud Storage and network/logging resources can incur charges. Set a budget alert before deploying. Use a dedicated training project; do not use production resources.

Set these values in PowerShell (replace placeholders):
```powershell
$PROJECT_ID="YOUR_GCP_PROJECT_ID"
$REGION="asia-south1"
$AR_REPO="hr-agentic"
$BUCKET="YOUR_GLOBALLY_UNIQUE_RELEASE_BUCKET"
gcloud auth login
gcloud config set project $PROJECT_ID
gcloud billing projects describe $PROJECT_ID
```
Enable APIs:
```powershell
gcloud services enable run.googleapis.com artifactregistry.googleapis.com cloudbuild.googleapis.com storage.googleapis.com iam.googleapis.com iamcredentials.googleapis.com sts.googleapis.com
```
Create Artifact Registry and bucket:
```powershell
gcloud artifacts repositories create $AR_REPO --repository-format=docker --location=$REGION --description="HR agentic training images"
gcloud storage buckets create gs://$BUCKET --location=$REGION --uniform-bucket-level-access
```
Grant the Cloud Build service account permission to write images and the deploy identity permission to deploy Cloud Run. IAM roles vary by project policy. Use least privilege and have an administrator validate the grants. Typical roles to evaluate include `roles/artifactregistry.writer`, `roles/run.admin`, `roles/iam.serviceAccountUser`, `roles/storage.objectCreator`, and the Cloud Build service agent permissions.

## 6. GitHub -> GCP authentication (recommended: Workload Identity Federation)

Do not save service-account JSON keys in GitHub. Configure Workload Identity Federation (WIF) following Google's current official GitHub Actions guide:
https://github.com/google-github-actions/auth

Create:
- A Workload Identity Pool and GitHub OIDC provider restricted to your repository.
- A dedicated deploy service account.
- A WIF binding allowing only your GitHub repository identity to impersonate that service account.
- GitHub repository variables: `GCP_PROJECT_ID`, `GCP_REGION`, `AR_REPOSITORY`, `RELEASE_BUCKET`.
- GitHub repository secrets: `GCP_WIF_PROVIDER` (full provider resource name), `GCP_SERVICE_ACCOUNT` (service-account email).

The deploy service account needs permission to deploy Cloud Run, act as the runtime service account, access the image repository and write release manifests. Cloud Build's build identity needs Artifact Registry write access. Do not grant Owner or Editor just to make a tutorial work.

## 7. DEV build and deployment

The workflow `.github/workflows/build-deploy-dev.yml` runs when code is pushed to `develop`. It:
1. Tests code.
2. Authenticates to GCP with WIF.
3. Runs `gcloud builds submit` to build the Dockerfile remotely.
4. Pushes an immutable image tagged with the commit SHA to Artifact Registry.
5. Deploys DEV Cloud Run service.
6. Calls `/health`.
7. Writes a release manifest to GCS.

Push a change to develop and inspect GitHub > Actions.

## 8. Promote the same image to SANDBOX, UAT and PRODUCTION

Configure GitHub Environments named exactly:
- sandbox
- uat
- production

Add required reviewers to `uat` and `production` (and optionally sandbox). Add the GCP WIF secrets/variables at repository level or environment level as appropriate.

After DEV succeeds, copy the exact commit SHA from the workflow run. In GitHub:
Actions > Promote existing image > Run workflow.
Enter the SHA as `image_tag`, and select sandbox, uat or production.

The promotion workflow verifies that the image exists and deploys that same image tag. It does not rebuild it. GitHub Environment protection rules can pause UAT/production for approval.

**Safety:** Do not configure production until you have a dedicated training project, verified IAM, budget alerts, backups and explicit approval. Start with DEV, then SANDBOX. Production is intentionally manual.

## 9. Rollback exercise

Cloud Run keeps revisions. To inspect:
```powershell
gcloud run revisions list --service hr-agentic-dev --region $REGION
```
To route traffic to a previous revision, first inspect the revision names and then:
```powershell
gcloud run services update-traffic hr-agentic-dev --region $REGION --to-revisions REVISION_NAME=100
```
Replace REVISION_NAME with a real revision. Never guess it.

## 10. Lessons / exercises

1. Initial commit and push to GitHub.
2. Create `develop`.
3. Create feature branch, change API response, commit and push.
4. Open PR and inspect CI.
5. Introduce a failing test; observe CI fail; fix it.
6. Create a merge conflict in two branches and resolve it.
7. Push to develop and inspect DEV build/deploy.
8. Inspect Artifact Registry image tags.
9. Promote same SHA to SANDBOX.
10. Configure UAT required reviewer and promote.
11. Practise rollback to a previous Cloud Run revision.
12. Study release manifests in GCS.

## Troubleshooting

- `git remote -v` empty: add your own GitHub remote; do not assume the sample lab remote is yours.
- CI cannot import `app`: run commands from repository root and retain `pytest.ini`.
- WIF permission denied: verify provider attribute conditions, service-account binding and GitHub repo identity.
- Artifact Registry denied: check Cloud Build identity has writer permission.
- Cloud Run deploy denied: check deploy identity roles and `iam.serviceAccounts.actAs`.
- Health check fails: inspect Cloud Run logs with `gcloud run services logs read SERVICE --region REGION`.

## Learning rule

Do one exercise at a time. Share the terminal output before moving to the next stage. Never commit secrets, tokens, private keys, `.env` files or real employee personal data.
