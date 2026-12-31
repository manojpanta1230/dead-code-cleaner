# Finder tools

Check each tool's own documentation for current options.

| Language | Tool | Command | Watch for |
|---|---|---|---|
| JavaScript / TypeScript | Knip | `npx --no-install knip` | entry files it does not know |
| Python | Vulture | `vulture . --min-confidence 80` | decorators, dynamic access |
| Go | deadcode | `deadcode -test ./...` | reflection, build tags, libraries |
| Other | compiler warnings, IDE inspection, text search | | partial coverage |
