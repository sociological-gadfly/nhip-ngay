# Run locally with GitHub CLI signed in as the repository owner.
param([Parameter(Mandatory=$true)][string]$ZipPath)
$ErrorActionPreference = "Stop"
$repo = "sociological-gadfly/nhip-ngay"
$envName = "android-release"
$login = gh api user --jq .login
if ($LASTEXITCODE -ne 0 -or $login -ne "sociological-gadfly") { throw "Sign in to GitHub CLI as sociological-gadfly first." }
Add-Type -AssemblyName System.IO.Compression.FileSystem
$zip = [IO.Compression.ZipFile]::OpenRead((Resolve-Path -LiteralPath $ZipPath).Path)
function Read-ZipEntry([string]$name) {
    $items = @($zip.Entries | Where-Object { $_.Name -eq $name })
    if ($items.Count -ne 1 -or $items[0].Length -gt 35000) { throw "Expected one small $name inside the ZIP." }
    $stream = $items[0].Open()
    $buffer = New-Object IO.MemoryStream
    try {
        $stream.CopyTo($buffer)
        if (!$buffer.Length) { throw "Empty $name" }
        return [Convert]::ToBase64String($buffer.ToArray())
    } finally { $stream.Dispose(); $buffer.Dispose() }
}
try {
    $keyData = Read-ZipEntry "key.jks"
    $passData = Read-ZipEntry "key.pass"
    $endpoint = "repos/$repo/environments/$envName"
    $existing = gh api "repos/$repo/environments" --paginate --jq '.environments[].name'
    if ($LASTEXITCODE -ne 0) { throw "Cannot read repository environments." }
    if (@($existing) -notcontains $envName) {
        '{"deployment_branch_policy":{"protected_branches":false,"custom_branch_policies":true}}' | gh api --method PUT $endpoint --input - --silent
        if ($LASTEXITCODE -ne 0) { throw "Cannot create the signing environment." }
        gh api --method POST "$endpoint/deployment-branch-policies" -f name=main -f type=branch --silent
        if ($LASTEXITCODE -ne 0) { throw "Cannot restrict signing to main." }
    }
    $policies = gh api "$endpoint/deployment-branch-policies" --jq '.branch_policies[] | [.type,.name] | join("/")'
    if ($LASTEXITCODE -ne 0 -or @($policies).Count -ne 1 -or $policies -ne "branch/main") {
        throw "Restrict the android-release environment to the main branch before saving secrets."
    }
    $keyData | gh secret set NHIP_KEY_B64 --repo $repo --env $envName
    if ($LASTEXITCODE -ne 0) { throw "Check the android-release environment and permissions." }
    $passData | gh secret set NHIP_PASS_B64 --repo $repo --env $envName
    if ($LASTEXITCODE -ne 0) { throw "Password secret was not saved." }
    Write-Host "Secrets saved. Use Actions > Release Android page > Run workflow on main."
} finally { $zip.Dispose(); $keyData=$null; $passData=$null }
