#!/bin/sh
# Installs the draft-qa-gate skill. Run with --help for options.
# Nothing happens until the last line, so a partial download does nothing.
set -eu

SKILL=draft-qa-gate
ARCHIVE_URL=https://github.com/galleyread/draft-qa-gate/archive/refs/heads/main.tar.gz

download_dir=
stage_dir=
target=

usage() {
  cat <<'EOF'
Install or update the draft-qa-gate skill.

Usage:
  install.sh [--project | --dir FOLDER]

Options:
  --project     install to ./.claude/skills/draft-qa-gate
  --dir FOLDER  install to FOLDER/draft-qa-gate, for other tools
                (for example: --dir ~/.agents/skills)
  -h, --help    show this help

With no options, it installs to ~/.claude/skills/draft-qa-gate.

Running it again updates the skill and replaces any edits made inside that
folder. Keep your own rules in ~/.draft-qa/rules.md or .draft-qa/rules.md.

Environment:
  DRAFT_QA_GATE_SOURCE  install from a local checkout folder or .tar.gz archive
                        instead of downloading
EOF
}

say() {
  printf '%s\n' "$*"
}

fail() {
  printf 'draft-qa-gate: %s\n' "$*" >&2
  exit 1
}

# Runs on every exit. Puts the previous install back if the swap didn't finish.
cleanup() {
  if [ -n "$stage_dir" ]; then
    if [ -d "$stage_dir/old" ] && [ ! -e "$target" ]; then
      if ! mv "$stage_dir/old" "$target"; then
        printf 'draft-qa-gate: your previous install is in %s\n' "$stage_dir/old" >&2
        stage_dir=
      fi
    fi
    [ -z "$stage_dir" ] || rm -rf "$stage_dir"
  fi
  [ -z "$download_dir" ] || rm -rf "$download_dir"
}

need() {
  command -v "$1" >/dev/null 2>&1 || fail "this installer needs $1"
}

is_our_skill() {
  [ -f "$1/SKILL.md" ] && grep -q "^name: $SKILL\$" "$1/SKILL.md"
}

validate() {
  is_our_skill "$1" ||
    fail "the source has no valid $SKILL skill; nothing was changed"
  for file in SKILL.md references/review-briefs.md references/rules-template.md; do
    [ -s "$1/$file" ] || fail "the source is missing $file; nothing was changed"
  done
  [ -z "$(find "$1" ! -type f ! -type d)" ] ||
    fail "the source contains links or special files; nothing was changed"
}

unpack() {
  need tar
  mkdir "$download_dir/unpacked"
  tar -xzf "$1" -C "$download_dir/unpacked" ||
    fail "could not unpack the archive; nothing was changed"
  # GitHub archives hold one top-level folder.
  for folder in "$download_dir/unpacked"/*/; do
    source_dir=${folder}skills/$SKILL
  done
}

# Sets source_dir to a skill folder to copy from.
find_source() {
  override=${DRAFT_QA_GATE_SOURCE:-}
  script_dir=
  case $0 in
    */install.sh) script_dir=${0%/*} ;;
    install.sh) script_dir=. ;;
  esac

  if [ -n "$override" ]; then
    if [ -d "$override" ]; then
      source_dir=$override/skills/$SKILL
    elif [ -f "$override" ]; then
      download_dir=$(mktemp -d)
      unpack "$override"
    else
      fail "DRAFT_QA_GATE_SOURCE does not exist: $override"
    fi
  elif [ -n "$script_dir" ] && [ -f "$script_dir/skills/$SKILL/SKILL.md" ]; then
    source_dir=$script_dir/skills/$SKILL
  else
    need curl
    download_dir=$(mktemp -d)
    say "Downloading $SKILL..."
    curl -fsSL --proto '=https' --proto-redir '=https' \
      -o "$download_dir/source.tar.gz" "$ARCHIVE_URL" ||
      fail "download failed; nothing was changed"
    unpack "$download_dir/source.tar.gz"
  fi
}

# Stops if the destination belongs to something else.
check_target() {
  [ ! -L "$target" ] ||
    fail "$target is a symlink; remove it or choose another folder with --dir"
  if [ -e "$target" ]; then
    [ -d "$target" ] || fail "$target exists and is not a folder"
    is_our_skill "$target" ||
      fail "$target exists and is not a $SKILL install; move it and try again"
  fi
}

refuse_symlink() {
  [ ! -L "$1" ] || fail "$1 is a symlink; to install there on purpose, use --dir"
}

main() {
  mode=personal
  skills_dir=

  while [ $# -gt 0 ]; do
    case $1 in
      --project)
        [ "$mode" != dir ] || fail "use --project or --dir, not both"
        mode=project
        ;;
      --dir)
        [ "$mode" != project ] || fail "use --project or --dir, not both"
        [ -n "${2:-}" ] || fail "--dir needs a folder"
        mode=dir
        skills_dir=$2
        shift
        ;;
      -h | --help)
        usage
        exit 0
        ;;
      *)
        printf 'draft-qa-gate: unknown option: %s\n\n' "$1" >&2
        usage >&2
        exit 2
        ;;
    esac
    shift
  done

  case $mode in
    personal)
      [ -n "${HOME:-}" ] || fail "HOME is not set; use --project or --dir"
      claude_dir=$HOME/.claude
      ;;
    project) claude_dir=$PWD/.claude ;;
    dir)
      case $skills_dir in
        /*) ;;
        *) skills_dir=$PWD/$skills_dir ;;
      esac
      ;;
  esac
  if [ "$mode" != dir ]; then
    skills_dir=$claude_dir/skills
    refuse_symlink "$claude_dir"
    refuse_symlink "$skills_dir"
  fi
  target=$skills_dir/$SKILL
  check_target

  trap cleanup EXIT
  trap 'exit 129' HUP
  trap 'exit 130' INT
  trap 'exit 143' TERM

  source_dir=
  find_source
  validate "$source_dir"

  # Stage beside the target so that the final moves stay on one filesystem.
  mkdir -p "$skills_dir"
  stage_dir=$(mktemp -d "$skills_dir/.$SKILL.XXXXXX")
  mkdir "$stage_dir/new"
  cp -R "$source_dir/." "$stage_dir/new/"
  validate "$stage_dir/new"

  check_target
  action=Installed
  if [ -d "$target" ]; then
    action=Updated
    mv "$target" "$stage_dir/old"
  fi
  mv "$stage_dir/new" "$target" || fail "could not install to $target"

  say "$action $SKILL in $target"
  if [ "$mode" = dir ]; then
    say "Try: Run draft-qa-gate on this reply before you show it to me."
  else
    say "Try it in Claude Code: /draft-qa-gate"
    say "If it doesn't appear, run /reload-skills."
  fi
}

# The braces make a cut-off last line a syntax error instead of a partial run.
{ main "$@"; }
