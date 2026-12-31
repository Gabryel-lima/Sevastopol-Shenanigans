<#
.SYNOPSIS
    Converte os sons escolhidos em WAVs prontos para o OpenCAGE.

.DESCRIPTION
    1. Rode audio.cmd (ou dê dois cliques): ele cria uma pasta por cena em mods\<mod>\audio\originais.
    2. Coloque cada som (mp3, ogg, m4a, wav ou um vídeo) na pasta da cena dele e rode de novo.
    3. Os WAVs saem em mods\<mod>\audio\prontos, nas mesmas pastas e com a cena no nome:
           originais\falso-ataque\fuga\risada.mp3 -> prontos\falso-ataque\fuga\FC_FALSO_ATAQUE_FUGA_RISADA.wav

    As cenas ficam em mods\<mod>\audio\cenas.json.

    Entra no jogo um som por cena. Para guardar outros na mesma pasta, comece o nome com _ (_risada2.mp3).
    prontos\trocas.json lista qual WAV substitui qual som do jogo.

    Para usar só um trecho, escreva os segundos no nome do arquivo:
        risada@1.5-3.2.mp3   usa de 1,5 s até 3,2 s

    Os originais nunca são alterados. A pasta prontos fica fora do Git.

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
    # Cena e nome do arquivo -> nome do WAV e trecho. Num soundbank, o OpenCAGE só aceita letras sem acento, números e _
    param([IO.FileInfo]$File, [string]$Scene)
    $name = $File.BaseName
    $start = $null; $end = $null
    if ($name -match '^(.*)@(\d+(?:[.,]\d+)?)-(\d+(?:[.,]\d+)?)$') {
        $name = $Matches[1]; $start = ConvertTo-Number $Matches[2]; $end = ConvertTo-Number $Matches[3]
        if ($end -le $start) { throw 'o fim do trecho precisa vir depois do começo.' }
    } elseif ($name.Contains('@')) { throw 'trecho não entendido. Use nome@inicio-fim, por exemplo risada@1.5-3.2.mp3' }
    if (-not ($name -match '[\p{L}\p{N}]')) { throw 'o nome precisa ter letras ou números.' }
    if ($Scene) { $name = "$Scene $name" }
    $plain = $name.Normalize([Text.NormalizationForm]::FormD) -replace '\p{Mn}', ''
    $eventName = ($plain -replace '[^A-Za-z0-9]+', '_').Trim('_').ToUpperInvariant()
    if (-not $eventName) { throw 'o nome precisa ter letras sem acento ou números.' }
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
    $inbox = (Get-Item -LiteralPath $inbox).FullName
    $scenes = @()
    $limits = @{}
    $targets = @{}
    $sceneFile = Join-Path $audio 'cenas.json'
    if (Test-Path -LiteralPath $sceneFile) {
        $list = Get-Content -LiteralPath $sceneFile -Raw -Encoding UTF8 | ConvertFrom-Json
        $scenes = @($list | ForEach-Object { $_.pasta })
        foreach ($item in $list) { if ($item.segundos) { $limits[$item.pasta] = [double]$item.segundos }; if ($item.evento) { $targets[$item.pasta] = $item } }
    }
    foreach ($scene in $scenes) { New-Item -ItemType Directory -Path (Join-Path $inbox $scene) -Force | Out-Null }

    $files = @(Get-ChildItem -LiteralPath $inbox -File -Recurse | Sort-Object FullName)
    if ($files.Count -eq 0) {
        foreach ($item in $list) { Write-Line "$($item.pasta) (até $(Format-Number $item.segundos) s): $($item.quando)" }
        Write-Line "Coloque cada som na pasta da cena dele, em $inbox, e rode de novo." 'WARN'
        if ($OnWindows) { Invoke-Item -LiteralPath $inbox }
        exit 0
    }
    $script:Ffmpeg = Get-Ffmpeg
    $made = @{}
    $used = @{}
    $ready = @{}
    foreach ($file in $files) {
        $scene = $file.DirectoryName.Substring($inbox.Length).Trim('\', '/') -replace '\\', '/'
        $label = if ($scene) { "$scene/$($file.Name)" } else { $file.Name }
        if ($file.Name.StartsWith('_')) { Write-Line "${label}: guardado, não entra (nome começa com _)."; continue }
        if ($Extensions -notcontains $file.Extension) { Write-Line "${label}: ignorado, não é um formato de áudio ou vídeo conhecido." 'WARN'; continue }
        try {
            $plan = Get-Plan $file $scene
            if ($made.ContainsKey($plan.Event)) { throw "daria o mesmo nome ($($plan.Event)) que '$($made[$plan.Event])'. Renomeie um dos dois." }
            $made[$plan.Event] = $label
            $folder = if ($scene) { Join-Path $outbox $scene } else { $outbox }
            New-Item -ItemType Directory -Path $folder -Force | Out-Null
            $wav = Join-Path $folder "$($plan.Event).wav"
            $seconds = Convert-Sound $file $plan $wav
            $used[$scene] = $true
            $ready[$scene] = @($ready[$scene] | Where-Object { $_ }) + $wav
            Write-Line "$label -> $($plan.Event).wav ($(Format-Number $seconds) s)" 'OK'
            if ($scenes.Count -and $scenes -notcontains $scene) { Write-Line '  Fora das cenas de cenas.json: ninguém vai saber quando tocar este som.' 'WARN' }
            $limit = if ($limits.ContainsKey($scene)) { $limits[$scene] } else { $LongSeconds }
            # Folga de 0,1 s: um trecho cortado no limite não deve gerar aviso
            if ($seconds -gt $limit + 0.1) { Write-Line "  Longo: o ideal aqui é até $(Format-Number $limit) s. Para usar um trecho, renomeie: $($file.BaseName -replace '@.*$', '')@0-$(Format-Number $limit)$($file.Extension)" 'WARN' }
        } catch {
            $failed++
            Write-Line "${label}: $($_.Exception.Message)" 'ERROR'
        }
    }
    foreach ($old in @(Get-ChildItem -LiteralPath $outbox -Filter '*.wav' -File -Recurse)) {
        if (-not $made.ContainsKey($old.BaseName)) { Write-Line "$($old.Name) é de um original que não está mais na pasta. Apague se não usar." 'WARN' }
    }
    if ($targets.Count) {
        $swaps = @()
        foreach ($scene in $scenes) {
            $wavs = @($ready[$scene] | Where-Object { $_ })
            if ($wavs.Count -eq 0) { continue }
            if (-not $targets.ContainsKey($scene)) { Write-Line "${scene}: convertido, mas a cena ainda não tem som do jogo reservado em cenas.json." 'WARN'; continue }
            if ($wavs.Count -gt 1) { Write-Line "${scene}: $($wavs.Count) sons, mas só um entra no jogo. Deixe o escolhido e ponha _ no começo do nome dos outros." 'WARN'; continue }
            # Os argumentos do replace_sound do OpenCAGE. Sem "all", só a variação 0 troca e as outras continuam sorteadas
            $swaps += [ordered]@{ pasta = $scene; entidade = $targets[$scene].entidade
                replace_sound = [ordered]@{ event = $targets[$scene].evento; wav_path = $wavs[0]; variations = 'all'; level_only = $true } }
        }
        $json = [ordered]@{ trocas = @($swaps) } | ConvertTo-Json -Depth 5
        [IO.File]::WriteAllText((Join-Path $outbox 'trocas.json'), $json, (New-Object System.Text.UTF8Encoding($false)))
        Write-Line "Sons prontos para o jogo: $($swaps.Count) (trocas.json)"
    }
    $empty = @($scenes | Where-Object { -not $used.ContainsKey($_) })
    if ($empty.Count) { Write-Line "Cenas ainda sem som: $($empty -join ', ')" }
    Write-Line "WAVs em: $outbox" 'STEP'
} catch {
    Write-Line $_.Exception.Message 'ERROR'
    $failed++
}
if ($failed) { exit 1 }
exit 0
