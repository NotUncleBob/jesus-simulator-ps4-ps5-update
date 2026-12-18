$ErrorActionPreference='Stop'
$env:TEMP=$PSScriptRoot
$env:TMP=$PSScriptRoot
$src=Join-Path $PSScriptRoot 'LibOrbisPkg-223b1a2a6640bd7385c6ee264e401b94972da7b8'
$paths=@(Get-ChildItem -LiteralPath (Join-Path $src 'LibOrbisPkg') -Filter '*.cs' -File -Recurse | Where-Object { $_.Name -notin @('AssemblyInfo.cs','PfsProperties.cs') } | ForEach-Object {$_.FullName})
$reader=Join-Path $src 'LibOrbisPkg/PFS/PfsProperties.cs'
$local=Join-Path $PSScriptRoot 'PfsProperties.cs'
$txt=[IO.File]::ReadAllText($reader).Replace('if(isApp && props.RootDir.GetFile("sce_sys/keystone") == null)','if(props.VolumeType == GP4.VolumeType.pkg_ps4_app && props.RootDir.GetFile("sce_sys/keystone") == null)')
if ($txt -eq [IO.File]::ReadAllText($reader)) {throw 'Unexpected project profile'}
if (-not (Test-Path -LiteralPath $local)){[IO.File]::WriteAllText($local,$txt)}
if ([IO.File]::ReadAllText($local) -ne $txt){throw 'Changed input'}
$paths+=@($local,(Join-Path $src 'LibOrbisPkgTests/TestHelper.cs'),(Join-Path $PSScriptRoot 'MenuPatch.cs'))
Add-Type -Path $paths -CompilerOptions '/unsafe','/define:CORE','/optimize' -IgnoreWarnings -WarningAction SilentlyContinue
[MenuPatch]::Build($PSScriptRoot)
