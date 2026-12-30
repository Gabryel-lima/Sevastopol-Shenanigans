<#
.SYNOPSIS
    Converte os sons escolhidos em WAVs prontos para o OpenCAGE.

.DESCRIPTION
    1. Coloque os sons em mods\<mod>\audio\originais (mp3, ogg, m4a, wav ou um vídeo).
    2. Rode audio.cmd (ou dê dois cliques nele).
    3. Os WAVs saem em mods\<mod>\audio\prontos, com o nome do evento de som.

    Para usar só um trecho, escreva os segundos no nome do arquivo:
        risada@1.5-3.2.mp3   usa de 1,5 s até 3,2 s e vira FC_RISADA.wav

    Os originais nunca são alterados. As duas pastas ficam fora do Git.

.EXAMPLE
    audio
#>
[CmdletBinding()]
param(
    [string]$Mod = 'false-contact',
    [string]$Prefix = 'FC_',
    # Volume percebido (LUFS) desejado e pico máximo (dBTP). Sons secos, como batidas, param antes, no pico
    [double]$Loudness = -20,
    [double]$Peak = -1.5,
    [string]$FfmpegPath
)

$ErrorActionPreference = 'Stop'
$Invariant = [Globalization.CultureInfo]::InvariantCulture
$OnWindows = $env:OS -eq 'Windows_NT'
$Extensions = '.wav', '.mp3', '.ogg', '.oga', '.opus', '.m4a', '.aac', '.flac', '.wma', '.mp4', '.mkv', '.webm', '.mov', '.avi'
$LongSeconds = 10

function Write-Line {
    param([string]$Message, [string]$Level = 'INFO')
    $colors = @{ OK = 'Green'; WARN = 'Yellow'; ERROR = 'Red'; STEP = 'Cyan'; INFO = 'Gray' }
    Write-Host "[$Level] $Message" -ForegroundColor $colors[$Level]
}

function Find-Ffmpeg {
    if ($FfmpegPath) {
        if (-not (Test-Path -LiteralPath $FfmpegPath -PathType Leaf)) { throw "ffmpeg não encontrado em '$FfmpegPath'." }
        return $FfmpegPath
    }
    $found = Get-Command ffmpeg -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($found) { return $found.Path }
    return $null
}

function Get-Ffmpeg {
    $path = Find-Ffmpeg
    if ($path) { return $path }
    if (-not $OnWindows -or -not (Get-Command winget -ErrorAction SilentlyContinue)) {
        throw 'Falta o ffmpeg. Instale-o e rode de novo (Windows: winget install --id Gyan.FFmpeg -e).'
    }
    if ((Read-Host 'Falta o ffmpeg, que faz a conversão. Instalar agora pelo winget? (S/N)') -notmatch '^[SsYy]') { throw 'Sem o ffmpeg não dá para converter.' }
    & winget install --id Gyan.FFmpeg -e | Out-Host
    # O instalador muda o PATH do Windows, mas não o desta janela já aberta
    $env:Path = @($env:Path, [Environment]::GetEnvironmentVariable('Path', 'Machine'), [Environment]::GetEnvironmentVariable('Path', 'User')) -join ';'
    $path = Find-Ffmpeg
    if (-not $path) { throw 'O ffmpeg ainda não aparece. Feche esta janela e rode de novo.' }
    return $path
}

function Invoke-Ffmpeg {
    # Processo direto: no PowerShell 5.1, redirecionar stderr de um programa vira erro
    param([string[]]$Arguments)
    $info = New-Object System.Diagnostics.ProcessStartInfo
    $info.FileName = $script:Ffmpeg
    $info.Arguments = (@('-hide_banner', '-nostdin', '-nostats') + $Arguments | ForEach-Object { '"' + $_ + '"' }) -join ' '
    $info.UseShellExecute = $false
    $info.RedirectStandardError = $true
    $info.StandardErrorEncoding = New-Object System.Text.UTF8Encoding($false)
    $process = [System.Diagnostics.Process]::Start($info)
    $text = $process.StandardError.ReadToEnd()
    $process.WaitForExit()
    if ($process.ExitCode -ne 0) {
        $last = @($text -split "`r?`n" | Where-Object { $_.Trim() }) | Select-Object -Last 1
        throw "o ffmpeg não conseguiu ler: $last"
    }
    return $text
}

function ConvertTo-Number { param([string]$Text) return [double]::Parse(($Text -replace ',', '.'), $Invariant) }
function Format-Number { param([double]$Value) return $Value.ToString('0.###', $Invariant) }

function Get-Plan {
    # Nome do arquivo -> nome do evento e trecho. O OpenCAGE só aceita letras sem acento, números e _
    param([IO.FileInfo]$File)
    $name = $File.BaseName
    $start = $null; $end = $null
    if ($name -match '^(.*)@(\d+(?:[.,]\d+)?)-(\d+(?:[.,]\d+)?)$') {
        $name = $Matches[1]; $start = ConvertTo-Number $Matches[2]; $end = ConvertTo-Number $Matches[3]
        if ($end -le $start) { throw 'o fim do trecho precisa vir depois do começo.' }
    } elseif ($name.Contains('@')) { throw 'trecho não entendido. Use nome@inicio-fim, por exemplo risada@1.5-3.2.mp3' }
    $plain = $name.Normalize([Text.NormalizationForm]::FormD) -replace '\p{Mn}', ''
    $eventName = ($plain -replace '[^A-Za-z0-9]+', '_').Trim('_').ToUpperInvariant()
    if (-not $eventName) { throw 'o nome precisa ter letras ou números.' }
    if (-not $eventName.StartsWith($Prefix)) { $eventName = $Prefix + $eventName }
    return [PSCustomObject]@{ Event = $eventName; Start = $start; End = $end }
}

function Convert-Sound {
    param([IO.FileInfo]$File, $Plan, [string]$Destination)
    $cut = @()
    if ($null -ne $Plan.Start) { $cut = @('-ss', (Format-Number $Plan.Start), '-t', (Format-Number ($Plan.End - $Plan.Start))) }
    # Mono; corta silêncio das pontas para o som sair junto com o ping; 20 ms de fade para não estalar no fim
    $trim = 'silenceremove=start_periods=1:start_threshold=-50dB'
    $shape = "aformat=channel_layouts=mono,aresample=48000,$trim,areverse,$trim,afade=t=in:d=0.02,areverse"
    $source = $cut + @('-i', $File.FullName, '-map', '0:a:0', '-vn')

    $report = Invoke-Ffmpeg ($source + @('-af', "$shape,loudnorm=print_format=json", '-f', 'null', '-'))
    $level = @{}
    foreach ($key in 'input_i', 'input_tp') {
        $m = [regex]::Match($report, '"' + $key + '"\s*:\s*"([^"]+)"')
        $level[$key] = if ($m.Success -and $m.Groups[1].Value -match '^-?\d') { ConvertTo-Number $m.Groups[1].Value } else { $null }
    }
    if ($null -eq $level.input_tp) { throw 'não há som nesse arquivo ou nesse trecho.' }
    # Ganho fixo, sem comprimir. Sons curtos demais (menos de 0,4 s) não têm medida de volume: usa só o pico
    $gain = $Peak - $level.input_tp
    if ($null -ne $level.input_i -and $level.input_i -gt -70) { $gain = [Math]::Min($gain, $Loudness - $level.input_i) }

    $partial = "$Destination.partial"
    try {
        Invoke-Ffmpeg ($source + @('-af', "$shape,volume=$(Format-Number $gain)dB", '-ac', '1', '-ar', '48000', '-c:a', 'pcm_s16le',
                '-map_metadata', '-1', '-fflags', '+bitexact', '-f', 'wav', '-y', $partial)) | Out-Null
        $seconds = ((Get-Item -LiteralPath $partial).Length - 44) / 96000
        if ($seconds -le 0) { throw 'a conversão saiu vazia.' }
        Move-Item -LiteralPath $partial -Destination $Destination -Force
    } finally {
        if (Test-Path -LiteralPath $partial) { Remove-Item -LiteralPath $partial -Force }
    }
    return $seconds
}

# --- Execução ---

$failed = 0
try {
    if ($Mod -notmatch '^[A-Za-z0-9_-]+$') { throw "Nome de mod inválido: $Mod" }
    if ($Prefix -notmatch '^[A-Z0-9_]*$') { throw 'O prefixo só pode ter letras maiúsculas, números e _.' }
    $modFolder = Join-Path (Join-Path $PSScriptRoot 'mods') $Mod
    if (-not (Test-Path -LiteralPath (Join-Path $modFolder 'mod.json'))) { throw "Mod não encontrado: $modFolder" }
    $audio = Join-Path $modFolder 'audio'
    $inbox = Join-Path $audio 'originais'
    $outbox = Join-Path $audio 'prontos'
    New-Item -ItemType Directory -Path $inbox, $outbox -Force | Out-Null

    $files = @(Get-ChildItem -LiteralPath $inbox -File | Sort-Object Name)
    if ($files.Count -eq 0) {
        Write-Line "Coloque os sons em $inbox e rode de novo." 'WARN'
        if ($OnWindows) { Invoke-Item -LiteralPath $inbox }
        exit 0
    }
    $script:Ffmpeg = Get-Ffmpeg
    $made = @{}
    foreach ($file in $files) {
        if ($Extensions -notcontains $file.Extension) { Write-Line "$($file.Name): ignorado, não é um formato de áudio ou vídeo conhecido." 'WARN'; continue }
        try {
            $plan = Get-Plan $file
            if ($made.ContainsKey($plan.Event)) { throw "daria o mesmo nome ($($plan.Event)) que '$($made[$plan.Event])'. Renomeie um dos dois." }
            $made[$plan.Event] = $file.Name
            $seconds = Convert-Sound $file $plan (Join-Path $outbox "$($plan.Event).wav")
            Write-Line "$($file.Name) -> $($plan.Event).wav ($(Format-Number $seconds) s)" 'OK'
            if ($seconds -gt $LongSeconds) { Write-Line "  Longo para um susto. Para usar um trecho, renomeie: $($file.BaseName -replace '@.*$', '')@0-3$($file.Extension)" 'WARN' }
        } catch {
            $failed++
            Write-Line "$($file.Name): $($_.Exception.Message)" 'ERROR'
        }
    }
    foreach ($old in @(Get-ChildItem -LiteralPath $outbox -Filter '*.wav' -File)) {
        if (-not $made.ContainsKey($old.BaseName)) { Write-Line "$($old.Name) é de um original que não está mais na pasta. Apague se não usar." 'WARN' }
    }
    Write-Line "WAVs em: $outbox" 'STEP'
} catch {
    Write-Line $_.Exception.Message 'ERROR'
    $failed++
}
if ($failed) { exit 1 }
exit 0
