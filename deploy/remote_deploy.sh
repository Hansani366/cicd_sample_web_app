#!/bin/sh
# Runs on the test server. The deploy job in .gitlab-ci.yml copies this file and
# docker-compose.yml to the app folder and writes .env there. Then it runs this script.
#
# Usage: sh remote_deploy.sh <app folder>
#
# It touches only this app (ISD-008 and ISD-023). It never runs `docker system prune`.
set -eu

APP_DIR="${1:?Give the app folder, for example /opt/cicd-sample-app}"
cd "$APP_DIR"

# Read the image names and the tag that the deploy job wrote into .env
BACKEND_IMAGE=$(grep '^BACKEND_IMAGE=' .env | cut -d= -f2-)
WEB_IMAGE=$(grep '^WEB_IMAGE=' .env | cut -d= -f2-)
APP_TAG=$(grep '^APP_TAG=' .env | cut -d= -f2-)

echo "Deploying $APP_TAG"

# Pull only the images of this release. The database image is pinned in the compose file.
docker compose pull
# The deploy job logged in to Docker Hub before this script. Log out after the pull
# so the token does not stay on the shared server.
docker logout >/dev/null 2>&1 || true

# Start the new release. --wait returns when every container is healthy.
docker compose up -d --no-build --remove-orphans --wait

# Remove the older images of this app only (FR-043). A rollback pulls them again.
for image in "$BACKEND_IMAGE" "$WEB_IMAGE"; do
  docker image ls "$image" --format '{{.Repository}}:{{.Tag}}' \
    | grep -v ":$APP_TAG\$" \
    | xargs -r docker rmi >/dev/null 2>&1 || true
done

docker compose ps
