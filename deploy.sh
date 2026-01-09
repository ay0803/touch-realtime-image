#!/bin/bash

# Build the project
npm run build

# Navigate into the build output directory
cd dist

# Init a new repo inside dist to push ONLY this folder
git init
git checkout -b gh-pages
git add -A
git commit -m 'deploy'

# Push to the gh-pages branch of the original repo
git push -f https://github.com/ay0803/touch-realtime-image.git gh-pages

cd -
