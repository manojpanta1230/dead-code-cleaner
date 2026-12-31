# Finder tools

Check each tool's own documentation for current options.

| Language | Tool | Command | Watch for |
|---|---|---|---|
| JavaScript / TypeScript | Knip | `npx --no-install knip` | entry files it does not know |
| JS / TS (zero-install fallback) | ESLint / TypeScript | `npx eslint . --rule "@typescript-eslint/no-unused-vars: warn"` or `npx tsc --noEmit --noUnusedLocals --noUnusedParameters` | only catches local/file-level unused symbols, not unused files |
| Python | Vulture | `vulture . --min-confidence 60` | decorators, dynamic access; verify each result |
| Go | deadcode | `deadcode -test ./...` | reflection, build tags, libraries |
| Rust | cargo / clippy | `cargo clippy --all-targets -- -W dead_code` | feature flags, macros, public crates |
| Java / Kotlin | compiler / Detekt / SpotBugs | `javac -Xlint:all` or `detekt` | reflection, Spring/DI annotations |
| C / C++ | compiler / cppcheck | `gcc -Wall -Wunused` or `cppcheck --enable=unusedFunction .` | `#ifdef` platform branches, headers |
| C# / .NET | Roslyn analyzers | `dotnet build /p:TreatWarningsAsErrors=false` | reflection, ASP.NET controllers |
| PHP | PHPStan / Psalm | `vendor/bin/phpstan analyse` or `psalm --find-dead-code` | magic methods, Laravel/Symfony DI |
| Ruby | RuboCop / debride | `debride .` or `rubocop` | metaprogramming, Rails callbacks |
| Dart / Flutter | Dart analyzer | `dart analyze` | code generation (`*.g.dart`) |
| Other | compiler warnings, IDE inspection, text search | | partial coverage |
