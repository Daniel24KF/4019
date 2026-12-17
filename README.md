# Local Ravenfield Android port investigation

This repository contains a **read-only, local inspection tool**, not the game and not an Android port. The Python inspector itself performs no network requests, installation or game execution. The optional manually triggered GitHub Actions workflow downloads and inspects the linked archive on a GitHub-hosted runner; it does not build or execute the game.

## What we know — and what we don't

We have not inspected your archive or game files. A [developer announcement](https://store.steampowered.com/news/posts/?feed=steam_community_announcements&appids=636480&appgroupname=Ravenfield&enddate=1651245157) says Ravenfield moved from Unity 5.6 to Unity 2020.3 for EA26; which version your particular copy uses, including the patch version, remains unverified. A [Windows Steam depot listing](https://steamdb.info/depot/636481/) shows managed Unity DLLs for one release, but doesn't establish the backend of your copy.

A released Unity player is **not** a Unity project. Mono assemblies may permit partial code analysis, while IL2CPP uses native code; neither restores the original source, editor settings, project metadata, package dependencies, scene authoring files, or asset import settings. Extracted or reconstructed assets/code may be incomplete or legally restricted. A working Android project is **not established as feasible** from a released build alone. Access to the original project and rights to adapt it are the best path. If you don't have those, any reconstruction is a substantial, uncertain manual engineering effort. Check the applicable license and permissions before reverse engineering, adapting or distributing anything; don't upload game files to GitHub.

Even with a project, porting requires checking Android-compatible plug-ins and Steam integration, graphics/shaders, input and touch UI, memory, performance, and the target device. A Windows player executable or its desktop native libraries cannot simply be rebuilt for Android. A local automated build becomes sensible only after a project actually opens and builds and its Android dependencies are resolved.

## 1. Prepare files locally

1. Use a copy you are authorized to inspect. The linked third-party archive's contents and provenance are unverified. Prefer a trusted official installation. Do not run an untrusted executable or disable security protections.
2. If your copy is an archive, inspect its listing first with a trusted archive utility. Check the uncompressed size and available disk space, then extract to a new folder on your laptop; do not run files inside it. Extraction can require several GB. The inspector does **not** read or extract `.rar` files. If you need an archive utility or Python, ask before installing one.
3. Obtain these repository files on your laptop, for example via Git if already installed. Keep the game and extracted files outside the repository.

## 2. Inspect locally

Requires Python 3; no third-party Python packages. Open a terminal in the repository folder and run one of these, substituting your actual extracted game directory:

```powershell
# Windows PowerShell
py -3 scripts/inspect_ravenfield.py "D:\Games\Ravenfield"
```

```sh
# Linux / macOS
python3 scripts/inspect_ravenfield.py "$HOME/Games/Ravenfield"
```

The tool looks for Unity data folders within six directory levels, scans up to 4 MiB each of a few relevant files for version strings, and reports backend indicators and Steam-named files in common locations. It makes no network requests, writes no files and does not execute the game. It may not recognize unusual or incomplete layouts. Multiple version strings are candidates, not necessarily the engine's exact version. `Assembly-CSharp.dll` without IL2CPP metadata suggests Mono; IL2CPP metadata plus its native library suggests IL2CPP. Neither is proof if files are missing or mixed.

Paste the output here **after removing usernames and private folder paths**. Please don't upload game assets, DLLs or the archive. If the result is inconclusive, a filename-only listing of the game folder, its `*_Data` folder and `Managed` or `il2cpp_data` folders can help. An existing Unity `Player.log` can also corroborate the engine version: search it for `Initialize engine version`, but don't run an untrusted game to create one. Logs can contain personal paths; share only the relevant version line after redaction.

## 3. Resource and build decision

Your 2-core, 4 GB laptop should be adequate for this small inspection, but a full Unity import and Android build could be very slow or fail from memory pressure. Unity's current [6.3 requirements](https://docs.unity3d.com/6000.3/Documentation/Manual/system-requirements.html) recommend at least 8 GB RAM for the Editor; requirements differ by editor version and project. Editor, Android SDK/NDK/JDK, project cache and output can take substantial disk space. No installation is being proposed yet. If we find a viable project, we can first check the exact editor's requirements and free disk space, then ask before any large download; we can then consider a GitHub Actions build, provided a buildable project and the necessary rights and Android dependencies exist.

## Tests for the inspector

```sh
python3 -m unittest discover -s tests -v
```

## Optional: GitHub Actions inspection

The `Inspect game files` workflow (triggered by pushes to this working branch or manually once registered) downloads the linked MediaFire archive onto a GitHub-hosted Linux runner, checks the archive listing, extracts it and runs the read-only inspector. It uploads only `inspection-report.txt` (one-day retention), not the archive or game files, and attempts cleanup even on failure. Logs and artifacts are visible to people with access to workflow runs; in a public repository logs may be public. Report filenames may include names embedded in the archive. GitHub Actions usage and storage limits apply.

The workflow caps the download at 8 GiB, listed unpacked size at 15 GiB and entries at 100,000, and times out after 60 minutes. These are safeguards, not a guarantee that runner disk space or memory will suffice. The MediaFire page might block automated access, require interaction, change its layout, or provide an unsupported archive. In those cases the workflow fails without inspecting; do not bypass access controls. It does not verify the archive's authenticity; the source is untrusted. No game code is executed intentionally.

To run: commit and push this branch, make sure Actions is enabled, then select **Actions → Inspect game files → Run workflow** and select this branch. GitHub only displays manually dispatched workflows when the workflow file exists on the default branch; if it isn't there yet, it must first be merged into the default branch or dispatched another supported way after the workflow is registered. Check the run logs and download the report artifact if present. Do not add the archive or extracted files to Git.
