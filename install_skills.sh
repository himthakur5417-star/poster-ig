#!/bin/bash
# Install motion-graphics-skills into this project.
#
# Usage:
#   ./install_skills.sh [git_url]
#
# The repo is cloned (or updated) from the URL below if the local source folder
# is missing, then every skill folder is copied into .agents/skills/.
set -euo pipefail

REPO_URL="${1:-git@github.com:charlie947/motion-graphics-skills.git}"
SOURCE_DIR="motion-graphics-skills"
SKILLS_SRC="$SOURCE_DIR/skills"

# Fetch the repo if we don't already have the skills locally.
if [ ! -d "$SKILLS_SRC" ]; then
  echo "Cloning skills from $REPO_URL ..."
  if [ -d "$SOURCE_DIR" ]; then
    rm -rf "$SOURCE_DIR"
  fi
  git clone "$REPO_URL" "$SOURCE_DIR"
else
  echo "Using existing source at $SKILLS_SRC"
fi

# Create destination folder
mkdir -p .agents/skills

# Copy each skill folder if not already present
count=0
for skill in "$SKILLS_SRC"/*; do
  [ -f "$skill/SKILL.md" ] || continue
  name="$(basename "$skill")"
  destination=".agents/skills/$name"
  if [ -e "$destination" ] || [ -L "$destination" ]; then
    echo "Preserved existing skill: $destination"
  else
    cp -R "$skill" "$destination" || { echo "Failed to copy $skill"; exit 1; }
    echo "Installed skill: $destination"
    count=$((count + 1))
  fi
done

echo "Done. Copied $count new skill(s) into .agents/skills/."
