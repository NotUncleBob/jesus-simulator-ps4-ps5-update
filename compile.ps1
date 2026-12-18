$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
$env:ZIG_GLOBAL_CACHE_DIR=Join-Path $pwd 'zcg'
$env:ZIG_LOCAL_CACHE_DIR=Join-Path $pwd 'zcl'
$env:TEMP=$pwd.Path
$env:TMP=$pwd.Path
$zig=(Resolve-Path -LiteralPath .\devtools\ziglang\zig.exe).Path
$py=(Get-Command python -ErrorAction Stop).Source
& $py -X utf8 -B verify.py
if ($LASTEXITCODE){throw 'inputs'}
& $py -X utf8 -B atlas7.py
if ($LASTEXITCODE){throw 'compass'}
& $py -X utf8 -B catalog.py
if ($LASTEXITCODE) { throw 'catalog' }
& $zig cc -target x86_64-freestanding-none -mcpu=x86_64 -O2 -ffreestanding -fPIE -fno-stack-protector -fno-unwind-tables -fno-asynchronous-unwind-tables -mno-red-zone -fno-builtin -g0 -c language.c -o language.o
if ($LASTEXITCODE) { throw 'language' }
& $zig cc -target x86_64-freestanding-none -c menu.S -o menu.o
if ($LASTEXITCODE) { throw 'asm' }
& $zig ld.lld -e drawText -T layout.ld menu.o language.o -o locale.elf
if ($LASTEXITCODE) { throw 'link' }
Get-Item -LiteralPath .\locale.elf | Select-Object Name,Length

& $py -B -X utf8 emulate.py
if ($LASTEXITCODE) {throw 'emulation'}
& {
   & $py -X utf8 -B language_module.py
   if ($LASTEXITCODE){throw 'module'}
}

& ./build.ps1
