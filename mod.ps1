<#
.SYNOPSIS
    Automação dos mods de Alien: Isolation (OpenCAGE).

.DESCRIPTION
    mod setup               Acha o jogo, faz o primeiro backup e registra o jogo no OpenCAGE.
    mod status              Mostra jogo, OpenCAGE, backups e mods instalados. Não altera nada.
    mod backup              Copia AI.exe e saves para fora do jogo (-Level inclui um nível).
    mod restore -Item Exe   Devolve do backup: Exe, Saves ou Level (com -Level).
    mod find                Procura o jogo de novo e mostra onde está. Não altera o jogo.
    mod install             Instala a versão mais nova de mods\<mod>\releases, substituindo a anterior.
    mod uninstall           Desativa e remove o mod; os outros mods continuam.
    mod update              git pull e depois install.
    mod export -Version X   Empacota as mudanças do nível em releases\<mod>-X.omp.

    install, uninstall e export usam o Mod Manager do OpenCAGE pelo OpenCAGE.MCP.exe:
    um mod de Alien fica dentro dos arquivos do nível, não basta copiar arquivos.

    install, uninstall e update aceitam -Mod com um ou mais nomes, separados por vírgula,
    ou 'todos'. Sem -Mod, e havendo mais de um mod, aparece uma lista para escolher.
    O install.cmd da raiz abre essa lista; o de cada pasta de mod instala só aquele mod.

.EXAMPLE
    mod install -Mod false-contact,outro-mod

.EXAMPLE
    mod backup -Level PRODUCTION\TECH_HUB
#>
[CmdletBinding()]
param(
    [Parameter(Position = 0)]
    [ValidateSet('help', 'setup', 'find', 'status', 'backup', 'restore', 'install', 'uninstall', 'update', 'export')]
    [string]$Command = 'help',
    [string[]]$Mod,
    [string]$GamePath,
    [string]$OpenCagePath,
    [ValidateSet('Exe', 'Saves', 'Level')]
    [string]$Item,
    [string]$Level,
    [string]$Version,
    [string]$BackupRoot,
    [switch]$Force
)

$ErrorActionPreference = 'Stop'
$Root = $PSScriptRoot
$ConfigFile = Join-Path $Root 'config.local.json'
$LogDir = Join-Path $Root 'logs'
$LogFile = Join-Path $LogDir 'mod.log'
if (-not $BackupRoot) {
    $BackupRoot = Join-Path ([Environment]::GetFolderPath('UserProfile')) 'AlienIsolationMods\backups'
}

function Write-Log {
    param([string]$Message, [string]$Level = 'INFO')
    $line = '[{0}][{1}] {2}' -f (Get-Date -Format 'HH:mm:ss'), $Level, $Message
    Add-Content -LiteralPath $LogFile -Value $line -Encoding UTF8
    $colors = @{ OK = 'Green'; WARN = 'Yellow'; ERROR = 'Red'; STEP = 'Cyan'; INFO = 'Gray' }
    Write-Host $line -ForegroundColor $colors[$Level]
}

function Confirm-Action {
    param([string]$Question)
    if ($Force) { return }
    if ((Read-Host "$Question (S/N)") -notmatch '^[SsYy]') { throw 'Cancelado. Nada foi alterado.' }
}

# --- Configuração local: o que foi detectado uma vez não é procurado de novo ---

function Get-Config {
    $config = @{}
    if (Test-Path -LiteralPath $ConfigFile) {
        $saved = Get-Content -LiteralPath $ConfigFile -Raw -Encoding UTF8 | ConvertFrom-Json
        foreach ($p in $saved.PSObject.Properties) { $config[$p.Name] = $p.Value }
    }
    return $config
}

function Save-Config {
    param([string]$Key, [string]$Value)
    $config = Get-Config
    $config[$Key] = $Value
    $config | ConvertTo-Json | Set-Content -LiteralPath $ConfigFile -Encoding UTF8
}

# --- Localização ---

# A busca do jogo mora em Find-Game.ps1; aqui só fica a lembrança do resultado.
. ([IO.Path]::Combine($Root, 'Find-Game.ps1'))

function Get-Game {
    param([switch]$Fresh)
    $remembered = if ($Fresh) { '' } else { (Get-Config)['GamePath'] }
    $game = Get-GameFolder -Path $GamePath -Remembered $remembered
    if ($game -ne $remembered) { Save-Config 'GamePath' $game }
    return $game
}

function Get-OpenCage {
    $candidates = @($OpenCagePath, (Get-Config)['OpenCagePath'])
    foreach ($library in @(Get-AllSteamLibraries)) {
        $candidates += @(Get-ChildItem -Path (Join-Path $library 'steamapps\common\*\OpenCAGE.MCP.exe') -ErrorAction SilentlyContinue | ForEach-Object { $_.DirectoryName })
    }
    foreach ($c in $candidates) {
        if ($c -and (Test-Path -LiteralPath (Join-Path $c 'OpenCAGE.MCP.exe'))) {
            Save-Config 'OpenCagePath' $c
            return $c
        }
    }
    return $null
}

function Register-Game {
    # O OpenCAGE guarda as instalações em GameDirectories; a primeira é a que ele abre
    param([string]$Game, [string]$Folder)
    $file = Join-Path $Folder 'OpenCAGE Settings.json'
    $settings = [PSCustomObject]@{}
    if (Test-Path -LiteralPath $file) { $settings = Get-Content -LiteralPath $file -Raw -Encoding UTF8 | ConvertFrom-Json }
    $current = @()
    if ($settings.PSObject.Properties['GameDirectories']) { $current = @($settings.GameDirectories | Where-Object { $_ }) }
    if ($current.Count -and (Resolve-GameFolder $current[0]) -eq $Game) { Write-Log 'O jogo já está registrado no OpenCAGE.' 'OK'; return }
    if (Get-Process -Name 'OpenCAGE' -ErrorAction SilentlyContinue) { throw 'Feche o OpenCAGE (inclusive a janela que pede o AI.exe) e rode o setup de novo.' }
    if (Test-Path -LiteralPath $file) { Copy-Item -LiteralPath $file -Destination "$file.bak" -Force }
    $all = @($Game) + @($current | Where-Object { (Resolve-GameFolder $_) -ne $Game })
    $settings | Add-Member -NotePropertyName 'GameDirectories' -NotePropertyValue $all -Force
    $json = $settings | ConvertTo-Json -Depth 50
    # Sem BOM, como o próprio OpenCAGE grava
    [IO.File]::WriteAllText($file, $json, (New-Object System.Text.UTF8Encoding($false)))
    Write-Log 'Jogo registrado no OpenCAGE: ele não vai mais pedir o AI.exe.' 'OK'
}

function Get-StoreName {
    param([string]$Game)
    # Mesmos marcadores que o OpenCAGE usa (CathodeLib, PatchManager.GetPlatform)
    if (Test-Path -LiteralPath (Join-Path $Game 'STEAM_API.DLL')) { return 'STEAM' }
    if (Test-Path -LiteralPath (Join-Path $Game 'EOSSDK-Win32-Shipping.dll')) { return 'EPIC_GAMES_STORE' }
    if (Test-Path -LiteralPath (Join-Path $Game 'GALAXY.DLL')) { return 'GOG' }
    return 'DESCONHECIDA'
}

function Assert-GameClosed {
    if (Get-Process -Name 'AI' -ErrorAction SilentlyContinue) { throw 'Feche o Alien: Isolation primeiro (processo AI.exe).' }
}

function Get-SaveFolders {
    $folders = @()
    foreach ($base in 'ApplicationData', 'LocalApplicationData', 'MyDocuments') {
        $root = [Environment]::GetFolderPath($base)
        if (-not $root) { continue }
        $path = Join-Path $root 'The Creative Assembly\Alien Isolation'
        if (Test-Path -LiteralPath $path) { $folders += [PSCustomObject]@{ Key = "saves-$base"; Path = $path } }
    }
    return $folders
}

# --- Backup e restauração ---

function Get-LevelInfo {
    param([string]$Game)
    $name = ($Level -replace '/', '\').Trim('\')
    if (-not $name -or $name -match '\.\.|:') { throw 'Informe o nível, por exemplo: -Level PRODUCTION\TECH_HUB' }
    $path = Join-Path (Join-Path (Join-Path $Game 'DATA') 'ENV') $name
    return [PSCustomObject]@{ Key = 'level-' + ($name -replace '\\', '_'); Path = $path }
}

function Copy-Verified {
    # Copia arquivo ou pasta e confere o resultado
    param([string]$Source, [string]$Destination)
    Copy-Item -LiteralPath $Source -Destination $Destination -Recurse -Force
    if (Test-Path -LiteralPath $Source -PathType Leaf) {
        if ((Get-FileHash -LiteralPath $Source).Hash -ne (Get-FileHash -LiteralPath $Destination).Hash) { throw "Cópia corrompida: $Destination" }
        return
    }
    $a = Get-ChildItem -LiteralPath $Source -Recurse -File -Force | Measure-Object Length -Sum
    $b = Get-ChildItem -LiteralPath $Destination -Recurse -File -Force | Measure-Object Length -Sum
    if ($a.Count -ne $b.Count -or $a.Sum -ne $b.Sum) { throw "Cópia incompleta: $Destination" }
}

function New-Backup {
    param([string]$Game, [string]$Label = 'manual')
    if ($Level) {
        $levelInfo = Get-LevelInfo $Game
        if (-not (Test-Path -LiteralPath $levelInfo.Path -PathType Container)) { throw "Nível não encontrado: $($levelInfo.Path)" }
    }
    $name = '{0}-{1}' -f (Get-Date -Format 'yyyyMMdd-HHmmss-fff'), $Label
    $target = Join-Path $BackupRoot $name
    # Pasta .partial até o fim: um backup interrompido nunca é usado para restaurar
    $partial = "$target.partial"
    New-Item -ItemType Directory -Path $partial -Force | Out-Null
    Copy-Verified (Join-Path $Game 'AI.exe') (Join-Path $partial 'AI.exe')
    $saves = @(Get-SaveFolders)
    foreach ($s in $saves) { Copy-Verified $s.Path (Join-Path $partial $s.Key) }
    if ($Level) { Copy-Verified $levelInfo.Path (Join-Path $partial $levelInfo.Key) }
    [PSCustomObject]@{
        Game        = $Game
        Store       = Get-StoreName $Game
        ExeSha256   = (Get-FileHash -LiteralPath (Join-Path $Game 'AI.exe')).Hash
        # O OpenCAGE cria MODTOOLS e altera o AI.exe ao iniciar o jogo
        BeforeTools = -not (Test-Path -LiteralPath (Join-Path (Join-Path $Game 'DATA') 'MODTOOLS'))
        Saves       = $saves.Count
    } | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $partial 'backup.json') -Encoding UTF8
    Move-Item -LiteralPath $partial -Destination $target
    Write-Log "Backup criado: $target" 'OK'
    if ($saves.Count -eq 0) { Write-Log 'Nenhuma pasta de saves encontrada: os saves NÃO estão neste backup.' 'WARN' }
}

function Get-Backups {
    param([string]$Game)
    foreach ($dir in @(Get-ChildItem -Path $BackupRoot -Directory -ErrorAction SilentlyContinue | Sort-Object Name)) {
        $info = Join-Path $dir.FullName 'backup.json'
        if ($dir.Name -like '*.partial' -or -not (Test-Path -LiteralPath $info)) { continue }
        $data = Get-Content -LiteralPath $info -Raw -Encoding UTF8 | ConvertFrom-Json
        if ($data.Game -eq $Game) { [PSCustomObject]@{ Path = $dir.FullName; Name = $dir.Name; Info = $data } }
    }
}

function Restore-Folder {
    # Só tira a pasta atual do caminho depois que a cópia nova está pronta
    param([string]$Source, [string]$Destination)
    $new = "$Destination.restaurando"
    $old = "$Destination.antes"
    foreach ($p in $new, $old) { if (Test-Path -LiteralPath $p) { throw "Sobrou de uma restauração anterior, verifique: $p" } }
    Copy-Verified $Source $new
    if (Test-Path -LiteralPath $Destination) { Move-Item -LiteralPath $Destination -Destination $old }
    try { Move-Item -LiteralPath $new -Destination $Destination }
    catch {
        if (Test-Path -LiteralPath $old) { Move-Item -LiteralPath $old -Destination $Destination }
        throw
    }
    if (Test-Path -LiteralPath $old) { Remove-Item -LiteralPath $old -Recurse -Force }
}

function Invoke-Restore {
    param([string]$Game)
    if (-not $Item) { throw 'Diga o que restaurar: -Item Exe, Saves ou Level.' }
    Assert-GameClosed
    $backups = @(Get-Backups $Game)
    switch ($Item) {
        'Exe' { $key = 'AI.exe' }
        'Saves' { $key = 'saves-*' }
        'Level' { $levelInfo = Get-LevelInfo $Game; $key = $levelInfo.Key }
    }
    $usable = @($backups | Where-Object { Test-Path -Path (Join-Path $_.Path $key) })
    if ($usable.Count -eq 0) { throw "Nenhum backup contém '$key'." }
    # Exe: o mais antigo é o mais próximo do original. Saves e nível: o mais recente.
    $chosen = if ($Item -eq 'Exe') { $usable[0] } else { $usable[-1] }
    if ($Item -eq 'Exe' -and -not $chosen.Info.BeforeTools) {
        Write-Log 'Este AI.exe foi copiado depois do OpenCAGE e pode já estar alterado. Para o original, use Verify na Epic.' 'WARN'
    }
    Confirm-Action "Restaurar $Item de $($chosen.Name)?"
    New-Backup -Game $Game -Label 'antes-de-restaurar'
    switch ($Item) {
        'Exe' { Copy-Verified (Join-Path $chosen.Path 'AI.exe') (Join-Path $Game 'AI.exe') }
        'Saves' {
            foreach ($dir in Get-ChildItem -Path $chosen.Path -Directory -Filter 'saves-*') {
                $base = [Environment]::GetFolderPath(($dir.Name -replace '^saves-', ''))
                Restore-Folder $dir.FullName (Join-Path $base 'The Creative Assembly\Alien Isolation')
            }
        }
        'Level' { Restore-Folder (Join-Path $chosen.Path $key) $levelInfo.Path }
    }
    Write-Log "$Item restaurado de $($chosen.Name)" 'OK'
}

# --- OpenCAGE pelo protocolo MCP (JSON-RPC, uma mensagem por linha) ---

$script:Mcp = $null
$script:McpId = 0

function Send-Mcp {
    param([hashtable]$Message)
    $Message['jsonrpc'] = '2.0'
    $json = $Message | ConvertTo-Json -Depth 20 -Compress
    # Bytes diretos: o PowerShell 5.1 escreveria na codificação do console
    $bytes = (New-Object System.Text.UTF8Encoding($false)).GetBytes($json + "`n")
    $script:Mcp.StandardInput.BaseStream.Write($bytes, 0, $bytes.Length)
    $script:Mcp.StandardInput.BaseStream.Flush()
}

function Invoke-Mcp {
    param([string]$Method, [hashtable]$Params)
    $script:McpId++
    Send-Mcp @{ id = $script:McpId; method = $Method; params = $Params }
    while ($true) {
        $line = $script:Mcp.StandardOutput.ReadLine()
        if ($null -eq $line) { throw 'O OpenCAGE.MCP.exe encerrou sem responder.' }
        if (-not $line.Trim()) { continue }
        $reply = $line | ConvertFrom-Json
        if (-not ($reply.PSObject.Properties['id']) -or $reply.id -ne $script:McpId -or $reply.PSObject.Properties['method']) { continue }
        if ($reply.PSObject.Properties['error']) { throw "OpenCAGE: $($reply.error.message)" }
        return $reply.result
    }
}

function Invoke-Tool {
    param([string]$Name, [hashtable]$Arguments)
    $result = Invoke-Mcp 'tools/call' @{ name = $Name; arguments = $Arguments }
    $text = @($result.content | Where-Object { $_.type -eq 'text' } | ForEach-Object { $_.text })
    if ($result.isError) { throw "OpenCAGE ($Name): $($text -join ' ')" }
    foreach ($t in $text) {
        try { return ($t | ConvertFrom-Json) } catch { continue }
    }
    throw "Resposta inesperada do OpenCAGE ($Name): $($text -join ' ')"
}

function Connect-OpenCage {
    param([string]$Game)
    $folder = Get-OpenCage
    if (-not $folder) { throw 'OpenCAGE não encontrado. Instale pela Steam, ou informe -OpenCagePath.' }
    Write-Log 'Conectando ao OpenCAGE (se estiver fechado, ele abre; a Steam precisa estar aberta)...' 'STEP'
    $info = New-Object System.Diagnostics.ProcessStartInfo
    $info.FileName = Join-Path $folder 'OpenCAGE.MCP.exe'
    $info.WorkingDirectory = $folder
    $info.UseShellExecute = $false
    $info.RedirectStandardInput = $true
    $info.RedirectStandardOutput = $true
    $info.StandardOutputEncoding = New-Object System.Text.UTF8Encoding($false)
    $script:Mcp = [System.Diagnostics.Process]::Start($info)
    Invoke-Mcp 'initialize' @{ protocolVersion = '2025-06-18'; capabilities = @{}; clientInfo = @{ name = 'mod.ps1'; version = '1.0' } } | Out-Null
    Send-Mcp @{ method = 'notifications/initialized' }
    # As ferramentas agem na instalação aberta no editor: conferir que é a certa
    $open = @((Invoke-Tool 'game_directories' @{ action = 'list' }).installs | Where-Object { $_.open_now })
    if ($open.Count -ne 1 -or (Resolve-GameFolder $open[0].path) -ne $Game) {
        throw "O OpenCAGE está aberto em outra instalação ($($open.path -join ', ')). Em Options > Manage Game Directories, torne '$Game' a padrão e reinicie o OpenCAGE."
    }
}

function Disconnect-OpenCage {
    if (-not $script:Mcp) { return }
    try { $script:Mcp.StandardInput.Close() } catch { }
    if (-not $script:Mcp.WaitForExit(5000)) { $script:Mcp.Kill() }
    $script:Mcp = $null
}

# --- Mods ---

function Get-ModInfo {
    param([string]$Id)
    if ($Id -notmatch '^[A-Za-z0-9_-]+$') { throw "Nome de mod inválido: $Id" }
    $folder = Join-Path (Join-Path $Root 'mods') $Id
    $file = Join-Path $folder 'mod.json'
    if (-not (Test-Path -LiteralPath $file)) { throw "Mod não encontrado: $file" }
    $info = Get-Content -LiteralPath $file -Raw -Encoding UTF8 | ConvertFrom-Json
    $result = [PSCustomObject]@{
        Id = $Id; Name = $info.name; Author = $info.author; Description = $info.description; Levels = @($info.levels)
        Releases = (Join-Path $folder 'releases'); Release = $null
    }
    $result.Release = Get-LatestRelease $result
    return $result
}

function Get-LatestRelease {
    param($Info)
    $pattern = '^' + [regex]::Escape($Info.Id) + '-(\d+\.\d+\.\d+)\.omp$'
    $all = foreach ($f in @(Get-ChildItem -Path $Info.Releases -Filter '*.omp' -ErrorAction SilentlyContinue)) {
        if ($f.Name -match $pattern) { [PSCustomObject]@{ Path = $f.FullName; Version = [version]$Matches[1] } }
    }
    return $all | Sort-Object Version | Select-Object -Last 1
}

function Get-AllMods {
    # Mod é toda pasta de mods\ com mod.json: um mod novo entra na lista sozinho
    $folders = @(Get-ChildItem -LiteralPath (Join-Path $Root 'mods') -Directory | Sort-Object Name)
    return @($folders | Where-Object { Test-Path -LiteralPath (Join-Path $_.FullName 'mod.json') } | ForEach-Object { Get-ModInfo $_.Name })
}

function Get-PackageText {
    param($Info)
    if ($Info.Release) { return [string]$Info.Release.Version }
    return 'sem pacote ainda'
}

function Select-Mods {
    # Os mods de -Mod ou, sem ele, os escolhidos na lista. -Packaged: 'todos' pula os que não têm pacote
    param([string]$Action, [switch]$Packaged)
    $all = @(Get-AllMods)
    if ($all.Count -eq 0) { throw 'Nenhum mod em mods\ (falta o mod.json).' }
    $everything = @($all | Where-Object { $_.Release -or -not $Packaged })
    # "a,b" chega como um texto só quando vem do mod.cmd
    $asked = @($Mod | ForEach-Object { "$_" -split ',' } | ForEach-Object { $_.Trim() } | Where-Object { $_ } | Select-Object -Unique)
    if ($asked -contains 'todos') { $chosen = $everything }
    elseif ($asked.Count) { $chosen = @($asked | ForEach-Object { Get-ModInfo $_ }) }
    elseif ($all.Count -eq 1) { $chosen = $all }
    else {
        Write-Host "Mods para ${Action}:" -ForegroundColor Cyan
        for ($i = 0; $i -lt $all.Count; $i++) { Write-Host "  [$($i + 1)] $($all[$i].Name) ($(Get-PackageText $all[$i])): $($all[$i].Description)" }
        $chosen = $null
        while ($null -eq $chosen) {
            $answer = "$(Read-Host 'Quais? Números separados por vírgula, T para todos, Enter para cancelar')".Trim()
            if (-not $answer) { throw 'Cancelado. Nada foi alterado.' }
            if ($answer -match '^[Tt]') { $chosen = $everything; break }
            $numbers = @($answer -split '[,\s]+' | Where-Object { $_ } | Select-Object -Unique)
            $valid = @($numbers | Where-Object { $_ -match '^\d{1,3}$' -and [int]$_ -ge 1 -and [int]$_ -le $all.Count })
            if ($numbers.Count -and $valid.Count -eq $numbers.Count) { $chosen = @($valid | ForEach-Object { $all[[int]$_ - 1] }) }
            else { Write-Host "Use números de 1 a $($all.Count)." -ForegroundColor Yellow }
        }
    }
    if ($Packaged) {
        $missing = @($chosen | Where-Object { -not $_.Release })
        if ($missing.Count) { throw "Ainda não há pacote de: $(@($missing | ForEach-Object { $_.Id }) -join ', '). Crie com: mod export -Mod <mod> -Version 0.1.0" }
        if (@($chosen).Count -eq 0) { throw 'Ainda não há pacote de nenhum mod. Crie com: mod export -Version 0.1.0' }
    }
    return @($chosen)
}

function Get-SingleMod {
    $chosen = @(Select-Mods 'empacotar')
    if ($chosen.Count -ne 1) { throw 'Escolha um mod só: -Mod <mod>' }
    return $chosen[0]
}

function Set-EnabledMods {
    param([string[]]$Ids)
    $plan = Invoke-Tool 'mods' @{ action = 'apply'; enabled = @($Ids); dry_run = $true }
    if ($plan.PSObject.Properties['problems']) { throw "O OpenCAGE apontou problemas: $($plan.problems -join '; ')" }
    if ($plan.PSObject.Properties['edited_since_installed']) {
        throw "Arquivos de mods instalados foram editados depois. Resolva no Mod Manager para não perder trabalho: $($plan.edited_since_installed -join ', ')"
    }
    foreach ($c in @($plan.conflicts)) { if ($c) { Write-Log "Conflito: $($c.text)" 'WARN' } }
    if ($plan.PSObject.Properties['own_changes_combined']) {
        Write-Log "Há mudanças suas nestes arquivos, que serão combinadas com o mod: $($plan.own_changes_combined -join ', ')" 'WARN'
        Confirm-Action 'Você está desenvolvendo nesta instalação? Aplicar mesmo assim?'
    }
    Invoke-Tool 'mods' @{ action = 'apply'; enabled = @($Ids) } | Out-Null
}

function Get-Library { return @((Invoke-Tool 'mods' @{ action = 'list'; limit = 1000 }).mods | Where-Object { $_ }) }
function Test-Enabled { param($Entry) return $Entry.status -ne 'disabled' -and $Entry.status -ne 'disabling pending' }

function Install-Mods {
    param([string]$Game, [object[]]$Mods)
    $names = @($Mods | ForEach-Object { "$($_.Name) $($_.Release.Version)" }) -join ', '
    Assert-GameClosed
    Confirm-Action "Instalar $names em ${Game}?"
    if (@(Get-Backups $Game).Count -eq 0) { New-Backup -Game $Game -Label 'antes-de-instalar' }
    Connect-OpenCage $Game
    $library = @(Get-Library)
    $enabled = @($library | Where-Object { Test-Enabled $_ } | ForEach-Object { $_.id })
    $replaced = @()
    foreach ($info in $Mods) {
        $new = (Invoke-Tool 'mods' @{ action = 'import'; path = $info.Release.Path }).imported
        # Cada exportação ganha um ID novo: a versão anterior é reconhecida pelo nome e autor
        $old = @($library | Where-Object { $_.name -eq $info.Name -and $_.author -eq $info.Author -and $_.id -ne $new } | ForEach-Object { $_.id })
        $replaced += $old
        # A versão nova fica na posição da antiga: a ordem decide quem vence num conflito
        $enabled = @(@($enabled | ForEach-Object { if ($old -contains $_) { $new } else { $_ } }) + $new | Select-Object -Unique)
    }
    # Uma aplicação só para todos: ou entram juntos, ou continua como estava
    Set-EnabledMods $enabled
    foreach ($id in $replaced) { Invoke-Tool 'mods' @{ action = 'remove'; id = $id } | Out-Null }
    Write-Log "Instalado: $names" 'OK'
}

function Uninstall-Mods {
    param([string]$Game, [object[]]$Mods)
    Assert-GameClosed
    Connect-OpenCage $Game
    $library = @(Get-Library)
    $mineIds = @()
    $names = @()
    foreach ($info in $Mods) {
        $mine = @($library | Where-Object { $_.name -eq $info.Name -and $_.author -eq $info.Author } | ForEach-Object { $_.id })
        if ($mine.Count) { $mineIds += $mine; $names += $info.Name } else { Write-Log "$($info.Name) não está instalado." 'INFO' }
    }
    if ($mineIds.Count -eq 0) { return }
    Confirm-Action "Remover $($names -join ', ')?"
    Set-EnabledMods @($library | Where-Object { (Test-Enabled $_) -and $mineIds -notcontains $_.id } | ForEach-Object { $_.id })
    foreach ($id in $mineIds) { Invoke-Tool 'mods' @{ action = 'remove'; id = $id } | Out-Null }
    Write-Log "Removido: $($names -join ', ')" 'OK'
}

function Export-Mod {
    param([string]$Game)
    $info = Get-SingleMod
    if ($Version -notmatch '^\d+\.\d+\.\d+$') { throw 'Informe a versão: mod export -Version 0.1.0' }
    if ($info.Levels.Count -eq 0) { throw "Preencha 'levels' em mods\$($info.Id)\mod.json: sem isso o pacote levaria mudanças de outros níveis." }
    $path = Join-Path $info.Releases "$($info.Id)-$Version.omp"
    if (Test-Path -LiteralPath $path) { throw "A versão $Version já existe. Use um número novo." }
    New-Item -ItemType Directory -Path $info.Releases -Force | Out-Null
    Connect-OpenCage $Game
    Invoke-Tool 'mods' @{
        action = 'export'; path = $path; name = $info.Name; author = $info.Author; description = $info.Description
        version = $Version; levels = @($info.Levels); include_configs = $false
    } | Out-Null
    if (-not (Test-Path -LiteralPath $path)) { throw "O OpenCAGE não gerou $path" }
    Write-Log "Pacote criado: $path" 'OK'
}

function Update-Project {
    & git -C $Root pull --ff-only
    if ($LASTEXITCODE -ne 0) { throw 'git pull falhou. Nada foi instalado.' }
    if (@(Get-AllMods | Where-Object { $_.Release }).Count -eq 0) { Write-Log 'Projeto atualizado. Ainda não há pacote de mod para instalar.' 'OK'; return }
    # Processo novo: o pull pode ter atualizado este próprio script
    $again = @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', (Join-Path $Root 'mod.ps1'), 'install', '-BackupRoot', $BackupRoot)
    if ($Mod) { $again += @('-Mod', ($Mod -join ',')) }
    if ($GamePath) { $again += @('-GamePath', $GamePath) }
    if ($OpenCagePath) { $again += @('-OpenCagePath', $OpenCagePath) }
    if ($Force) { $again += '-Force' }
    & (Get-Process -Id $PID).Path @again
    if ($LASTEXITCODE -ne 0) { throw 'O install falhou (veja acima).' }
}

function Invoke-Setup {
    param([string]$Game)
    Assert-GameClosed
    if (@(Get-Backups $Game).Count -eq 0) { New-Backup -Game $Game -Label 'inicial' }
    $folder = Get-OpenCage
    if ($folder) { Register-Game $Game $folder }
    Show-Status $Game
    if (-not $folder) { Write-Log 'Instale o OpenCAGE pela Steam e rode o setup de novo.' 'WARN' }
}

function Show-Status {
    param([string]$Game)
    $store = Get-StoreName $Game
    $cage = Get-OpenCage
    $backups = @(Get-Backups $Game)
    Write-Log "Jogo:      $Game"
    Write-Log "Loja:      $store" $(if ($store -eq 'DESCONHECIDA') { 'WARN' } else { 'OK' })
    Write-Log "AI.exe:    SHA-256 $((Get-FileHash -LiteralPath (Join-Path $Game 'AI.exe')).Hash)"
    if ($cage) { Write-Log "OpenCAGE:  $cage" 'OK' } else { Write-Log 'OpenCAGE:  não encontrado' 'WARN' }
    foreach ($s in @(Get-SaveFolders)) { Write-Log "Saves:     $($s.Path)" }
    if ($backups.Count) { Write-Log "Backups:   $($backups.Count), último $($backups[-1].Name)" 'OK' } else { Write-Log 'Backups:   nenhum. Rode: mod backup' 'WARN' }
    $ini = Join-Path $Game 'OpenCAGE.RuntimeUtils.ini'
    if ((Test-Path -LiteralPath $ini) -and (Select-String -LiteralPath $ini -Pattern '^\s*DontWriteSaves\s*=\s*1' -Quiet)) {
        Write-Log "'Don't write saves' está LIGADO: o jogo não salva nada, nem aberto pela Epic." 'WARN'
    }
    foreach ($info in @(Get-AllMods)) { Write-Log "Mod:       $($info.Id) ($(Get-PackageText $info))" }
}

# --- Execução ---

if ($Command -eq 'help') { Get-Help $PSCommandPath; exit 0 }
New-Item -ItemType Directory -Path $LogDir -Force | Out-Null
Set-Content -LiteralPath $LogFile -Encoding UTF8 -Value "mod $Command - $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
$exitCode = 0
try {
    # A escolha vem antes da busca: sem pacote, não há por que varrer os discos
    if ($Command -eq 'install') { $mods = @(Select-Mods 'instalar' -Packaged) }
    if ($Command -eq 'uninstall') { $mods = @(Select-Mods 'remover') }
    if ($Command -eq 'update') { Update-Project }
    else {
        $game = Get-Game -Fresh:($Command -eq 'find')
        switch ($Command) {
            'setup' { Invoke-Setup $game }
            'find' { Write-Log "Jogo: $game ($(Get-StoreName $game))" 'OK' }
            'status' { Show-Status $game }
            'backup' { Assert-GameClosed; New-Backup -Game $game }
            'restore' { Invoke-Restore $game }
            'install' { Install-Mods $game $mods }
            'uninstall' { Uninstall-Mods $game $mods }
            'export' { Export-Mod $game }
        }
    }
} catch {
    Write-Log $_.Exception.Message 'ERROR'
    $exitCode = 1
} finally {
    Disconnect-OpenCage
}
exit $exitCode
