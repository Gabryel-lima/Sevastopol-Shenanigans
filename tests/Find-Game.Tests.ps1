# Testa a busca do jogo numa árvore de pastas de mentira. Não precisa do jogo nem altera nada: .\tests\Find-Game.Tests.ps1
$ErrorActionPreference = 'Stop'
. ([IO.Path]::Combine((Split-Path -Parent $PSScriptRoot), 'Find-Game.ps1'))

$disk = [IO.Path]::Combine([IO.Path]::GetTempPath(), 'alien-busca-' + [Guid]::NewGuid().ToString('N'))

function New-Game {
    param([string]$Relative, [switch]$OnlyExe)
    $folder = [IO.Path]::GetFullPath([IO.Path]::Combine($disk, $Relative))
    [void][IO.Directory]::CreateDirectory($folder)
    if (-not $OnlyExe) { [void][IO.Directory]::CreateDirectory([IO.Path]::Combine($folder, 'DATA', 'ENV')) }
    [IO.File]::WriteAllText([IO.Path]::Combine($folder, 'AI.exe'), '')
    return $folder
}

function New-Text {
    param([string]$Relative, [string]$Text)
    $file = [IO.Path]::Combine($disk, $Relative)
    [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($file))
    [IO.File]::WriteAllText($file, $Text)
}

function Assert-Same {
    param([string]$What, $Expected, $Actual)
    $e = @($Expected | Sort-Object) -join ' | '
    $a = @($Actual | Sort-Object) -join ' | '
    if ($e -ne $a) { throw "Busca do jogo: $What. Esperado: [$e]. Veio: [$a]" }
}

try {
    $steam = New-Game 'd1/SteamLibrary/steamapps/common/Alien Isolation'
    $odd = New-Game 'd2/Backup/coisas [velhas]/Jogo da Ripley'
    [void](New-Game 'd2/steamapps/downloading/214490')   # baixando
    [void](New-Game 'd2/Windows/x')                      # pasta pulada
    [void](New-Game 'd2/outro programa' -OnlyExe)        # AI.exe que não é o jogo
    [void](New-Game 'd2/1/2/3/4/5/6/7/8/9')              # fundo demais
    $d1 = [IO.Path]::Combine($disk, 'd1')
    $d2 = [IO.Path]::Combine($disk, 'd2')

    Assert-Same 'lugar de costume' $steam (Select-GameFolders @(Get-UsualPaths @($d1, $d2)))
    Assert-Same 'busca acha pasta com nome qualquer' $odd (Select-GameFolders @(Search-GameExe $d2))
    Assert-Same 'disco que não existe' $null (Resolve-GameFolder 'Q:\nada')
    Assert-Same 'o próprio AI.exe serve' $steam (Resolve-GameFolder ([IO.Path]::Combine($steam, 'AI.exe')))
    Assert-Same 'repetidos viram um' $steam (Select-GameFolders @($steam, ($steam + [IO.Path]::DirectorySeparatorChar), $null, ''))

    $epicHome = New-Game 'usuario/Epic Games/AlienIsolation'
    Assert-Same 'Epic na pasta do usuário' $epicHome (Select-GameFolders @(Get-UsualPaths @([IO.Path]::Combine($disk, 'usuario'))))
    $xbox = New-Game 'd5/XboxGames/Alien Isolation/Content'
    Assert-Same 'Xbox usa a subpasta Content' $xbox (Select-GameFolders @(Get-UsualPaths @([IO.Path]::Combine($disk, 'd5'))))

    # O jogo está numa biblioteca que só o libraryfolders.vdf conhece.
    $client = [IO.Path]::Combine($disk, 'cliente')
    New-Text 'cliente/steamapps/libraryfolders.vdf' '"libraryfolders" { "0" { "path" "C:\\Steam" } "1" { "path"		"E:\\Jogos é\\SteamLibrary" } }'
    Assert-Same 'bibliotecas da Steam' @($client, 'C:\Steam', 'E:\Jogos é\SteamLibrary') (Get-SteamLibraries $client)

    # Pasta com nome que só o appmanifest sabe.
    $named = New-Game 'd4/SteamLibrary/steamapps/common/Nome Trocado'
    New-Text 'd4/SteamLibrary/steamapps/appmanifest_214490.acf' '"AppState" { "appid" "214490" "installdir"		"Nome Trocado" }'
    Assert-Same 'nome da pasta vem do appmanifest' $named (Select-GameFolders @(Get-SteamGamePaths ([IO.Path]::Combine($disk, 'd4', 'SteamLibrary'))))

    # O manifesto quebrado não pode derrubar a leitura dos outros, e outro jogo não conta.
    New-Text 'Epic/EpicGamesLauncher/Data/Manifests/1.item' '{ "DisplayName": '
    New-Text 'Epic/EpicGamesLauncher/Data/Manifests/2.item' (@{ InstallLocation = $epicHome } | ConvertTo-Json)
    New-Text 'Epic/EpicGamesLauncher/Data/Manifests/3.item' (@{ InstallLocation = 'E:\Epic\Outro' } | ConvertTo-Json)
    $epic = [IO.Path]::Combine($disk, 'Epic')
    Assert-Same 'manifestos da Epic' $epicHome (Select-GameFolders @(Get-EpicPaths $epic))
    New-Text 'Epic2/UnrealEngineLauncher/LauncherInstalled.dat' (@{ InstallationList = @(@{ InstallLocation = $epicHome }) } | ConvertTo-Json -Depth 5)
    Assert-Same 'lista da Epic' $epicHome (Get-EpicPaths ([IO.Path]::Combine($disk, 'Epic2')))

    # A barra só anda para a frente, e termina perto de 100.
    $seen = New-Object System.Collections.ArrayList
    function Write-Progress { param($Id, $Activity, $Status, $CurrentOperation, $PercentComplete, [switch]$Completed)
        if (-not $Completed) { [void]$seen.Add($PercentComplete) } }
    $ProgressMs = 0
    [void](Search-GameExe $disk)
    $ProgressMs = 200
    Remove-Item Function:\Write-Progress
    Assert-Same 'barra não volta' ($seen -join ' ') (($seen | Sort-Object) -join ' ')
    if ($seen[-1] -lt 80 -or $seen[-1] -gt 100) { throw "Busca do jogo: barra terminou em $($seen[-1])" }

    # As três etapas juntas, com as lojas e os discos trocados pelos de mentira.
    function Get-StorePaths { 'Q:\jogo que saiu daqui' }
    function Get-SearchRoots { $d2 }
    Assert-Same 'cai na busca quando as lojas não sabem' $odd (Find-Game)
    function Get-SearchRoots { $d1; $d2 }
    Assert-Same 'lugar de costume vem antes da busca' $steam (Find-Game)

    # A pasta lembrada: poupa a busca, e deixa de valer quando o jogo sai de lá.
    function Find-Game { throw 'não era para buscar' }
    Assert-Same 'lembrada poupa a busca' $steam (Get-GameFolder -Remembered $steam)
    Assert-Same 'pasta informada vence' $xbox (Get-GameFolder -Path $xbox -Remembered $steam)
    function Find-Game { $odd }
    Assert-Same 'jogo mudou de lugar' $odd (Get-GameFolder -Remembered 'Q:\velho')
    function Find-Game { $steam; $odd }
    function Read-Host { '2' }
    Assert-Same 'duas instalações: a pessoa escolhe' $odd (Get-GameFolder)

    Write-Host 'Busca do jogo: testes ok'
} finally {
    if ([IO.Directory]::Exists($disk)) { [IO.Directory]::Delete($disk, $true) }
}
