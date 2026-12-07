#!/bin/sh
set -eu

cd "$(dirname "$0")"
exec bundle exec jekyll serve --livereload "$@"
