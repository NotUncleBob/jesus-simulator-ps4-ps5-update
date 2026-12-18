# Rebuilding the 01.01 text update

I use the [published 01.01 patch](https://github.com/NotUncleBob/jesus-simulator-ps4-ps5-update/releases/download/v1.0.0/patch.pkg) as the starting point for edits. This is an incremental build. The sources here cover the language selector, translation data, compass and packaging tools. You also need the matching English PS4 game and the unpacked release. I tested the update with PS4Mount on PS5 Pro.

## Check or edit a translation

I split 603 game strings and four helper entries into one UTF-8 JSON file per language. Each file uses the same IDs. Keep the English strings intact because I use them as lookup keys. For example, `JS0208` preserves the original mistaken reference so the selector can recognize it. The corrected English output is `John 2:1-2`.

Run the following command with Python 3.12. This check needs only the standard library.

```sh
python -B verify.py --catalog-only
```

I check for duplicate, missing or extra IDs, empty values, unsupported characters and collisions between normalized English keys. I also check that both English forms of the Cana reference are present.

## Prepare a clean build directory

1. Copy the repository files to a clean directory. I use Python 3.12 on both platforms. Install the .NET 10 SDK for the cross-platform build or use the PowerShell 7 alternative on Windows. Keep Python assertions enabled.
2. Verify the release against the [SHA-256 in the README](README.md#project-files). Extract its `Media` and `sce_sys` directories into `selector/` with a compatible PKG extractor. I used full verification in PS5Upload. Keep the input PKG outside the build directory.
3. Copy the first 262,144 bytes of your English **CUSA55994 01.00** base package to `selector/EN.bin`. The build checks its digest before writing an update. Keep this file private.
4. Extract the source of [LibOrbisPkg at 223b1a2](https://github.com/thamrx/LibOrbisPkg/tree/223b1a2a6640bd7385c6ee264e401b94972da7b8) to `LibOrbisPkg-223b1a2a6640bd7385c6ee264e401b94972da7b8/`. It must contain both `LibOrbisPkg/` and `LibOrbisPkgTests/`.

### Linux x86-64

I tested the full Linux build with Python 3.12.13 and .NET SDK 10.0.405. I use a virtual environment so the dependencies stay in the build folder. The commands below assume that `dotnet --version` reports a 10.0 SDK and the inputs above are in place.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -B build.py
```

### Windows x64

I can run the same Python build from PowerShell with the .NET 10 SDK installed.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -B build.py
```

I also kept the PowerShell 7 build I used for the release. Run it from a fresh build folder with Python 3.12 on PATH.

```powershell
python -m pip install "Pillow>=10.1"
python -m pip install --target devtools ziglang==0.13.0 unicorn==2.1.4
python -B verify.py
./compile.ps1
```

## How I rebuild the selector

I use the two original compass strips in the release to reconstruct all four strips. English and Polish share one, Spanish, French and Italian share another, and Portuguese and German each need their own. I included a raster mask of the letter L from Eagle Lake for *leste*. The module builder checks the input and restores the original game code in memory before applying the rebuilt selector.

## Verify the result

I check all seven languages in the emulator, including 14 changes followed by simulated restarts and 10,108 compass positions. The compiler checks the size of the localization section. The package builder checks the module and atlas hashes, verifies the association with the English base and compares the packaged files to its inputs.

If you edit translations, the module digest will change. After reviewing the emulator output and the new digest reported by `language_module.py`, update **only the expected output** in `MenuPatch.cs` and `check7.py`, then run `python -B build.py --package-only`. For the PowerShell-only packaging step use `./build.ps1` in a fresh PowerShell process from that directory. Leave the release input digests unchanged. Use a fresh directory for a new compilation.

Extract the newly built `patch.pkg` into `confirm/` with full verification and run `python -B check7.py`. The package timestamp can change its overall digest. I compare the individual files, metadata, base association and PlayGo data. I also check that all eight scenes are unchanged.

I use the first mission to check live switching. Turn toward south and look for **165°, S, 195°, 210°**. Change languages mid-mission, check the next subtitle and the current objective, then close and reopen the game to check the saved selection.
