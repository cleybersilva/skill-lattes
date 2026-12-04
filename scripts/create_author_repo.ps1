param(
    [Parameter(Mandatory = $true)]
    [string]$Name,
    [ValidateSet("public", "private")]
    [string]$Visibility = "public",
    [string]$Description = "",
    [switch]$Push,
    [switch]$NoInit
)

$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true

if ([string]::IsNullOrWhiteSpace($Name)) { throw "Nome do repositório é obrigatório." }
if ($Name -in @(".", "..")) { throw "Nome de repositório inseguro." }
if ([IO.Path]::IsPathRooted($Name)) { throw "Caminho absoluto não permitido." }
if ($Name -match '[\/\\:\*\?\"\<\>\|\x00]') { throw "Caracteres proibidos no nome do repositório." }
if ($Name -match '^\.|^-' -or $Name -match '\.\.') { throw "Nome de repositório inseguro." }
$Reserved = @(".git", ".aios", ".claude", ".codex", ".opencode", "AI-Engineering-OS", "basic-memory")
if ($Name -in $Reserved) { throw "Nome reservado não permitido." }
if ($Name.Length -gt 100) { throw "Nome do repositório muito longo." }

$TemplateRoot = Join-Path $HOME "Templates/repo-author-card"
$ReadmeTemplate = Join-Path $TemplateRoot "author-card-template.md"
$LogoSource = Join-Path $TemplateRoot "logo-cesar.png"

if (-not (Test-Path -LiteralPath $ReadmeTemplate)) {
    throw "Template global não encontrado em $TemplateRoot"
}
if (-not (Test-Path -LiteralPath $LogoSource)) {
    throw "Logo global não encontrada em $LogoSource"
}

New-Item -ItemType Directory -LiteralPath $Name -Force | Out-Null
Set-Location -LiteralPath $Name
if (-not $NoInit) {
    git init -b main
}
New-Item -ItemType Directory -LiteralPath "assets" -Force | Out-Null
Copy-Item -LiteralPath $LogoSource -Destination "assets/logo-cesar.png" -Force
Copy-Item -LiteralPath $ReadmeTemplate -Destination "README.md" -Force

$visibilityArg = if ($Visibility -eq "public") { "--public" } else { "--private" }
if ($Push) {
    gh repo create $Name $visibilityArg --source=. --remote=origin --push
    git config branch.main.remote origin
    git config branch.main.merge refs/heads/main
}

Write-Output "Repositório preparado em $Name"
