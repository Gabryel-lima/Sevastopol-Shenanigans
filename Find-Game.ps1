<#
.SYNOPSIS
    Acha a pasta do Alien: Isolation (AI.exe com DATA\ENV ao lado). Só funções:
    quem precisa da pasta do jogo carrega este arquivo, para a busca existir num
    lugar só, sirva a quantos mods servir.

.DESCRIPTION
    Mesmo algoritmo do Find-Game.ps1 do TurboTraffic-IV (MIT, do mesmo autor),
    trocando só o que é próprio de cada jogo. Vai do barato para o caro e para na
    primeira etapa que achar algo:
      1. o que as lojas e o Windows anotam;
      2. os lugares de costume, em todos os discos e na pasta do usuário;
      3. busca recursiva pelo executável, em todos os discos.

    Caminhos passam pelo .NET, e não por Join-Path/Test-Path: esses dois dão erro
    quando a letra do disco não existe mais (SSD desconectado, biblioteca antiga).
#>

# ------------------------------------------------------------- próprio do jogo

$GameTitle = 'Alien: Isolation'
$GameExe = 'AI.exe'

# "AI.exe" é um nome comum: só vale com a pasta de níveis ao lado.
$GameData = 'DATA', 'ENV'

# A Xbox guarda o jogo nesta subpasta.
$GameSubfolders = @('Content')

# O nome da pasta muda de loja para loja, mas sempre tem isto.
$GameFolderPattern = 'Alien.*Isolation'
$SteamAppIds = @(214490)

# ------------------------------------------------------------- ajustes da busca

# De quanto em quanto tempo a barra se redesenha. A cada pasta deixaria a busca lenta.
$ProgressMs = 200

# Disco com menos que isto OCUPADO não tem como conter o jogo. Espaço livre não
# serve de filtro: o disco onde o jogo já está pode estar cheio.
$MinUsedBytes = 10GB

# Conta a partir da raiz do disco.
$MaxDepth = 8

$SkipFolders = @('Windows', 'Windows.old', '$Recycle.Bin', 'System Volume Information',
    'ProgramData', 'AppData', 'node_modules', '.git')

function Test-GameFolder {
    param([string]$Folder)
    return [IO.File]::Exists([IO.Path]::Combine($Folder, $GameExe)) -and
        [IO.Directory]::Exists([IO.Path]::Combine($Folder, $GameData[0], $GameData[1]))
}

# Devolve a pasta do jogo a partir dela mesma, da pasta de cima ou do próprio
# executável. Nada, se o jogo não estiver lá.
function Resolve-GameFolder {
    param([string]$Path)
    if ([string]::IsNullOrWhiteSpace($Path)) { return }
    try {
        $Path = [IO.Path]::GetFullPath($Path.Trim().Trim('"'))
        if ([IO.Path]::GetFileName($Path) -eq $GameExe) { $Path = [IO.Path]::GetDirectoryName($Path) }
        foreach ($sub in @('') + $GameSubfolders) {
            $folder = [IO.Path]::Combine($Path, $sub)
            if (-not (Test-GameFolder $folder)) { continue }
            # A raiz de um disco (D:\) precisa da barra
            if ($folder -eq [IO.Path]::GetPathRoot($folder)) { return $folder }
            return $folder.TrimEnd('\', '/')
        }
    } catch { } # caminho malformado no registro de alguma loja
}

# Caminhos entram, pastas válidas do jogo saem, sem repetição.
function Select-GameFolders {
    param([string[]]$Paths)
    return @(foreach ($path in $Paths) { Resolve-GameFolder $path }) | Sort-Object -Unique
}

# ------------------------------------------------------------- 1. lojas

# A Steam anota aqui todas as bibliotecas, em qualquer disco.
function Get-SteamLibraries {
    param([string]$SteamRoot)
    $SteamRoot
    $vdf = [IO.Path]::Combine($SteamRoot, 'steamapps', 'libraryfolders.vdf')
    if (-not [IO.File]::Exists($vdf)) { return }
    foreach ($m in [regex]::Matches([IO.File]::ReadAllText($vdf), '"path"\s*"([^"]+)"')) {
        $m.Groups[1].Value.Replace('\\', '\')
    }
}

# Onde o jogo fica numa biblioteca. O nome da pasta vem do appmanifest, que a Steam
# grava ao instalar; o padrão de nome cobre a falta dele.
function Get-SteamGamePaths {
    param([string]$Library)
    $apps = [IO.Path]::Combine($Library, 'steamapps')
    foreach ($id in $SteamAppIds) {
        $manifest = [IO.Path]::Combine($apps, "appmanifest_$id.acf")
        if (-not [IO.File]::Exists($manifest)) { continue }
        $m = [regex]::Match([IO.File]::ReadAllText($manifest), '"installdir"\s*"([^"]+)"')
        if ($m.Success) { [IO.Path]::Combine($apps, 'common', $m.Groups[1].Value) }
    }
    Get-NamedFolders ([IO.Path]::Combine($apps, 'common'))
}

# Subpastas com cara de Alien: Isolation.
function Get-NamedFolders {
    param([string]$Parent)
    if (-not [IO.Directory]::Exists($Parent)) { return }
    try { [IO.Directory]::GetDirectories($Parent) | Where-Object { [IO.Path]::GetFileName($_) -match $GameFolderPattern } }
    catch { } # sem permissão
}

# Entrada corrompida no registro dá erro fatal mesmo com SilentlyContinue, e a
# lista de programas de qualquer PC pode ter uma: por isso chave por chave.
function Read-Registry {
    param([string]$Pattern)
    foreach ($key in @(Get-Item -Path $Pattern -ErrorAction SilentlyContinue)) {
        try { Get-ItemProperty -LiteralPath $key.PSPath -ErrorAction SilentlyContinue } catch { }
    }
}

# Todas as bibliotecas da Steam neste PC. Serve também para achar o OpenCAGE.
function Get-AllSteamLibraries {
    $steam = @(
        (Read-Registry 'HKCU:\Software\Valve\Steam').SteamPath
        (Read-Registry 'HKLM:\SOFTWARE\WOW6432Node\Valve\Steam').InstallPath
        (Read-Registry 'HKLM:\SOFTWARE\Valve\Steam').InstallPath
    )
    # Steam fora do registro, mas no lugar padrão.
    foreach ($programs in @(${env:ProgramFiles(x86)}, $env:ProgramFiles)) {
        if ($programs) { $steam += [IO.Path]::Combine($programs, 'Steam') }
    }
    $all = foreach ($root in @($steam | Where-Object { $_ } | Sort-Object -Unique)) {
        try { Get-SteamLibraries $root } catch { }
    }
    # Disco da biblioteca desconectado: fica de fora
    return @($all | Where-Object { [IO.Directory]::Exists($_) } | ForEach-Object { [IO.Path]::GetFullPath($_) } | Sort-Object -Unique)
}

# A Epic guarda um .item (JSON) por jogo instalado, e uma lista com todos.
function Get-EpicPaths {
    param([string]$EpicFolder)
    $manifests = [IO.Path]::Combine($EpicFolder, 'EpicGamesLauncher', 'Data', 'Manifests')
    if ([IO.Directory]::Exists($manifests)) {
        foreach ($file in [IO.Directory]::GetFiles($manifests, '*.item')) {
            try { ([IO.File]::ReadAllText($file) | ConvertFrom-Json).InstallLocation } catch { } # manifesto pela metade
        }
    }
    $list = [IO.Path]::Combine($EpicFolder, 'UnrealEngineLauncher', 'LauncherInstalled.dat')
    if ([IO.File]::Exists($list)) {
        try { ([IO.File]::ReadAllText($list) | ConvertFrom-Json).InstallationList | ForEach-Object { $_.InstallLocation } } catch { }
    }
}

# O atalho da Epic (.url) guarda o caminho do executável no ícone.
function Get-ShortcutPaths {
    foreach ($base in 'DesktopDirectory', 'CommonDesktopDirectory', 'Programs', 'CommonPrograms') {
        $folder = [Environment]::GetFolderPath($base)
        if (-not $folder) { continue }
        foreach ($file in @(Get-ChildItem -LiteralPath $folder -Filter '*Alien*.url' -Recurse -ErrorAction SilentlyContinue)) {
            try { foreach ($line in [IO.File]::ReadAllLines($file.FullName)) { if ($line -match '^IconFile=(.+)$') { $Matches[1] } } } catch { }
        }
    }
}

# Sem filtrar pelo título: quem decide se é o jogo é o Test-GameFolder.
function Get-StorePaths {
    foreach ($library in @(Get-AllSteamLibraries)) {
        try { Get-SteamGamePaths $library } catch { }
    }
    foreach ($base in @('HKLM:\SOFTWARE\WOW6432Node', 'HKLM:\SOFTWARE', 'HKCU:\Software')) {
        Read-Registry "$base\GOG.com\Games\*" | ForEach-Object { $_.path }
        # Lista do "Aplicativos instalados": vale para qualquer loja que registre o jogo.
        Read-Registry "$base\Microsoft\Windows\CurrentVersion\Uninstall\*" | ForEach-Object { $_.InstallLocation }
    }
    $programData = [Environment]::GetFolderPath('CommonApplicationData')
    if ($programData) { Get-EpicPaths ([IO.Path]::Combine($programData, 'Epic')) }
    Get-ShortcutPaths
}

# ------------------------------------------------------------- 2. lugares de costume

function Get-UsualPaths {
    param([string[]]$Roots)
    foreach ($root in $Roots) {
        foreach ($parent in @('', 'Program Files (x86)', 'Program Files')) {
            foreach ($store in @('', 'Steam\steamapps\common', 'SteamLibrary\steamapps\common', 'Epic Games',
                    'GOG Games', 'GOG Galaxy\Games', 'XboxGames', 'Games', 'Jogos')) {
                $relative = [IO.Path]::Combine($parent, $store).Replace('\', [string][IO.Path]::DirectorySeparatorChar)
                Get-NamedFolders ([IO.Path]::Combine($root, $relative))
            }
        }
    }
}

# ------------------------------------------------------------- 3. busca nos discos

# Discos locais, internos ou USB. Rede e DVD ficam de fora.
function Get-SearchRoots {
    foreach ($drive in [IO.DriveInfo]::GetDrives()) {
        try {
            if (@('Fixed', 'Removable') -notcontains [string]$drive.DriveType -or -not $drive.IsReady) { continue }
            if (($drive.TotalSize - $drive.TotalFreeSpace) -ge $MinUsedBytes) { $drive.RootDirectory.FullName }
        } catch { } # disco travado (BitLocker) ou com defeito
    }
}

# Em largura, para achar primeiro o que está perto da raiz. Não usa
# "Get-ChildItem -Recurse" porque ele não deixa pular pastas: gastaria a maior
# parte do tempo dentro de C:\Windows. Não para no primeiro resultado: se houver
# duas cópias do jogo, quem escolhe é você.
#
# Não dá para saber de antemão quantas pastas há. Para a barra, o disco vale 100 e
# cada pasta reparte a sua fatia entre as filhas: a porcentagem nunca volta, mas é
# estimativa, não tempo.
function Search-GameExe {
    param([string]$Root)
    $queue = New-Object System.Collections.Queue
    $queue.Enqueue(@($Root, 0, 100.0))
    $done = 0.0
    $visited = 0
    $clock = [Diagnostics.Stopwatch]::StartNew()
    while ($queue.Count -gt 0) {
        $path, $depth, $share = $queue.Dequeue()
        $visited++
        if ($clock.ElapsedMilliseconds -ge $ProgressMs) {
            Write-Progress -Id 1 -Activity "Procurando o $GameTitle em $Root" -Status "$visited pastas vistas" -CurrentOperation $path -PercentComplete ([Math]::Min(100, [int]$done))
            $clock.Restart()
        }
        if (Test-GameFolder $path) {
            $path
            $done += $share
            continue
        }
        if ($depth -ge $MaxDepth) { $done += $share; continue }

        try { $children = (New-Object IO.DirectoryInfo $path).GetDirectories() }
        catch { $done += $share; continue } # sem permissão, ou caminho longo demais

        $inSteamApps = [IO.Path]::GetFileName($path) -eq 'steamapps'
        $next = @(foreach ($child in $children) {
            if ($SkipFolders -contains $child.Name) { continue }
            # Download da Steam pela metade: o exe pode já estar lá.
            if ($inSteamApps -and $child.Name -eq 'downloading') { continue }
            # Atalho de pasta (junção): o destino já é visitado, e pode dar volta.
            if ($child.Attributes -band [IO.FileAttributes]::ReparsePoint) { continue }
            $child.FullName
        })
        if ($next.Count -eq 0) { $done += $share }
        foreach ($folder in $next) { $queue.Enqueue(@($folder, ($depth + 1), ($share / $next.Count))) }
    }
    Write-Progress -Id 1 -Activity "Procurando o $GameTitle em $Root" -Completed
}

# ------------------------------------------------------------- tudo junto

function Find-Game {
    Write-Host "Procurando o $GameTitle pelas lojas..." -ForegroundColor Cyan
    $found = @(Select-GameFolders @(Get-StorePaths))
    if ($found.Count -gt 0) { return $found }

    $roots = @(Get-SearchRoots)
    Write-Host "Procurando nos lugares de costume ($($roots -join ' '))..." -ForegroundColor Cyan
    $found = @(Select-GameFolders @(Get-UsualPaths ($roots + @([Environment]::GetFolderPath('UserProfile')))))
    if ($found.Count -gt 0) { return $found }

    $all = foreach ($root in $roots) {
        Write-Host "Procurando o jogo em $root inteiro (pode levar alguns minutos)..." -ForegroundColor Cyan
        Search-GameExe $root
    }
    return Select-GameFolders @($all)
}

function Select-Game {
    $found = @(Find-Game)
    if ($found.Count -eq 0) {
        throw "Não achei o $GameTitle. Se ele ainda está baixando, espere terminar. Se já está instalado, informe -GamePath com a pasta do $GameExe."
    }
    if ($found.Count -eq 1) { return $found[0] }

    Write-Host "Achei mais de um ${GameTitle}:"
    for ($i = 0; $i -lt $found.Count; $i++) { Write-Host "  [$($i + 1)] $($found[$i])" }
    $n = 0
    do { $answer = Read-Host "Qual deles? (1 a $($found.Count))" }
    until ([int]::TryParse($answer, [ref]$n) -and $n -ge 1 -and $n -le $found.Count)
    return $found[$n - 1]
}

# A ordem dos instaladores: a pasta informada, a lembrada (se ainda valer), a busca.
# Quem chama é que guarda o resultado.
function Get-GameFolder {
    param([string]$Path, [string]$Remembered)
    if ($Path) {
        $typed = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Path.Trim().Trim('"'))
        $folder = Resolve-GameFolder $typed
        if (-not $folder) { throw "'$typed' não tem $GameExe e $($GameData -join '\')." }
        return $folder
    }
    if ($Remembered) {
        $folder = Resolve-GameFolder $Remembered
        if ($folder) { return $folder }
        Write-Host "O jogo não está mais em: $Remembered" -ForegroundColor Yellow
    }
    return Select-Game
}
