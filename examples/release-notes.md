# Example: release notes

Papertern is a fictional note-taking app.

## Context

Papertern 2.4.0 ships on February 9, 2027. The maintainer has a list of merged changes and wants notes that people will read before they update.

Facts available to the writer:

- New: a note can be saved as a PDF from File > Export > PDF.
- Fixed: on Windows, notes with an emoji in the title didn't sync.
- Changed: the `sync_interval` setting is now `sync.interval_seconds`. The old name is ignored, so sync goes back to the default of every 300 seconds. Both settings are in `papertern.toml`, and both are in seconds.
- Internal: the storage code was reorganized. Users won't notice a difference.
- Planned: a phone app. None of it is in this release.

## Before

```markdown
# Papertern 2.4.0 is here! 🎉

We've been hard at work on our biggest release yet! This update is packed with
exciting features, powerful improvements and bug fixes.

- PDF export
- Refactored storage layer for a more seamless experience
- Various bug fixes and improvements
- Renamed some settings
- Mobile app coming very soon!
```

## After

```markdown
# Papertern 2.4.0 (February 9, 2027)

## Before you update

If you set `sync_interval` in `papertern.toml`, rename it to
`sync.interval_seconds` and keep the same number. Papertern ignores the old name
and will sync every 300 seconds until you change it.

## New

- Save a note as a PDF from File > Export > PDF.

## Fixed

- Notes with an emoji in the title now sync on Windows.
```

## What the gate caught

- **A buried breaking change:** "Renamed some settings" gave no names and no steps. It now comes first, with the exact edit to make.
- **A promise:** the phone app isn't in this version, so it's out.
- **Work that readers can't see:** the storage cleanup was presented as a benefit.
- **"Various bug fixes":** there was one fix, and people who hit that bug will want to find it.
- **"Our biggest release yet":** nothing in the writer's facts supports it.
