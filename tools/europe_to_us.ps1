# Turns the Europe default.xbe in assets into the US one the build is recompiled from, with src/common/europe.patch
# (the same patch the game applies when it runs from Europe files). The Europe xbe is kept beside it as
# default.xbe.europa. Any other xbe is left as it is.
# powershell -NoProfile -ExecutionPolicy Bypass -File tools\europe_to_us.ps1 [assets\default.xbe]
param([string]$Xbe = "assets\default.xbe")
$ErrorActionPreference = "Stop"

$EuropeSha1 = "796ad8369354e48aa15644d4707dd70bd3bc3b4c"
$UsSha1 = "c5bfed25449c8212d7a976f15246e87ead57713f"
$Root = Split-Path -Parent $PSScriptRoot
$PatchPath = Join-Path $Root "src\common\europe.patch"

function Get-Sha1([byte[]]$Data) {
    $sha = [System.Security.Cryptography.SHA1]::Create()
    return (($sha.ComputeHash($Data) | ForEach-Object { $_.ToString("x2") }) -join "")
}

Add-Type -TypeDefinition @"
using System;
using System.Collections.Generic;
public static class EuropePatch {
    // the format written by tools/europe_patch.py and read by game_files.cpp
    public static byte[] Apply(byte[] from, byte[] patch) {
        int p = 0;
        Func<ulong> number = delegate {
            ulong n = 0; int shift = 0;
            while (true) {
                if (p >= patch.Length) throw new Exception("patch ends early");
                byte b = patch[p++];
                n |= (ulong)(b & 0x7F) << shift;
                if ((b & 0x80) == 0) return n;
                shift += 7;
            }
        };
        List<byte> output = new List<byte>(from.Length + 0x10000);
        ulong read = 0;
        while (p < patch.Length) {
            ulong copy = number();
            if (read > (ulong)from.Length || copy > (ulong)from.Length - read) throw new Exception("bad copy");
            int start = output.Count;
            for (ulong i = 0; i < copy; i++) output.Add(from[(int)(read + i)]);
            ulong changes = number();
            ulong at = 0;
            for (ulong i = 0; i < changes; i++) {
                at += number();
                if (at >= copy) throw new Exception("bad change");
                output[start + (int)at] = (byte)(output[start + (int)at] + patch[p++]);
                at++;
            }
            ulong added = number();
            for (ulong i = 0; i < added; i++) output.Add(patch[p++]);
            ulong end = read + copy;
            ulong move = number();
            ulong distance = move >> 1;
            if ((move & 1) == 0) read = end + distance;
            else {
                if (distance >= end) throw new Exception("bad move");
                read = end - distance - 1;
            }
        }
        return output.ToArray();
    }
}
"@

if (-not [System.IO.Path]::IsPathRooted($Xbe)) { $Xbe = Join-Path (Get-Location) $Xbe }
$data = [System.IO.File]::ReadAllBytes($Xbe)
$sha = Get-Sha1 $data
if ($sha -eq $UsSha1) { Write-Host "      default.xbe: US release"; exit 0 }
if ($sha -ne $EuropeSha1) {
    Write-Host "      default.xbe is not the US or the Europe release (SHA1 $sha), left as it is"
    exit 0
}
$us = [EuropePatch]::Apply($data, [System.IO.File]::ReadAllBytes($PatchPath))
if ((Get-Sha1 $us) -ne $UsSha1) { Write-Host "      the Europe xbe did not convert to the US one"; exit 1 }
$kept = "$Xbe.europa"
if (-not (Test-Path $kept)) { [System.IO.File]::WriteAllBytes($kept, $data) }
[System.IO.File]::WriteAllBytes($Xbe, $us)
Write-Host "      default.xbe: Europe release, converted to the US one (the original is default.xbe.europa)"
exit 0
