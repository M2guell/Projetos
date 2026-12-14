# =====================================================================
# Agenda o envio automatico da oracao (manha, tarde e noite) no
# Agendador de Tarefas do Windows.
#
# Cria, para cada periodo, DUAS tarefas:
#   1) "<nome>_Wake"  -> 3 min ANTES, apenas ACORDA o PC (WakeToRun)
#   2) "<nome>"       -> no horario, faz o ENVIO (tambem com WakeToRun)
#
# Como usar (uma unica vez, no PowerShell):
#   cd C:\Projetos\Oracao
#   powershell -ExecutionPolicy Bypass -File .\agendar_oracao.ps1
#
# Para REMOVER as tarefas:
#   powershell -ExecutionPolicy Bypass -File .\agendar_oracao.ps1 -Remover
# =====================================================================

param(
    [switch]$Remover
)

# --- Caminhos (ajuste se mudar o projeto de lugar) ---
$Python  = "C:\Projetos\Diversos\.venv\Scripts\python.exe"
$Script  = "C:\Projetos\Oracao\enviar_oracao.py"
$Pasta   = "C:\Projetos\Oracao"

# A tarefa COMEÇA 5 min antes (Hora) para dar tempo de o WhatsApp sincronizar.
# O script prepara tudo e só clica em ENVIAR no horário cheio (definido no
# CONFIG_PERIODOS do enviar_oracao.py: 06:00 / 12:00 / 18:00).
# O despertador (Wake) acorda o PC 3 min antes do início da tarefa.
$Tarefas = @{
    "Oracao_Manha" = @{ Periodo = "manha"; Hora = "05:55"; Wake = "05:52" }
    "Oracao_Tarde" = @{ Periodo = "tarde"; Hora = "11:55"; Wake = "11:52" }
    "Oracao_Noite" = @{ Periodo = "noite"; Hora = "17:55"; Wake = "17:52" }
}

# --- Remocao ---
if ($Remover) {
    foreach ($nome in $Tarefas.Keys) {
        foreach ($t in @($nome, "$($nome)_Wake")) {
            if (Get-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue) {
                Unregister-ScheduledTask -TaskName $t -Confirm:$false
                Write-Host "Removida: $t" -ForegroundColor Yellow
            }
        }
    }
    Write-Host "`nTarefas removidas." -ForegroundColor Green
    return
}

# --- Validacoes ---
if (-not (Test-Path $Python)) {
    Write-Host "[ERRO] Python nao encontrado em: $Python" -ForegroundColor Red
    return
}
if (-not (Test-Path $Script)) {
    Write-Host "[ERRO] Script nao encontrado em: $Script" -ForegroundColor Red
    return
}

function Remove-Se-Existe($nome) {
    if (Get-ScheduledTask -TaskName $nome -ErrorAction SilentlyContinue) {
        Unregister-ScheduledTask -TaskName $nome -Confirm:$false
    }
}

foreach ($nome in $Tarefas.Keys) {
    $periodo  = $Tarefas[$nome].Periodo
    $hora     = $Tarefas[$nome].Hora
    $wake     = $Tarefas[$nome].Wake
    $nomeWake = "$($nome)_Wake"

    # ---------- 1) Tarefa DESPERTADOR (3 min antes) ----------
    # Só acorda o PC. Roda um comando trivial (timeout) apenas para existir.
    Remove-Se-Existe $nomeWake
    $acaoWake = New-ScheduledTaskAction -Execute "cmd.exe" `
                    -Argument "/c timeout /t 1 >nul"
    $gatWake  = New-ScheduledTaskTrigger -Daily -At $wake
    $cfgWake  = New-ScheduledTaskSettingsSet -WakeToRun -StartWhenAvailable `
                    -ExecutionTimeLimit (New-TimeSpan -Minutes 2)
    Register-ScheduledTask -TaskName $nomeWake -Action $acaoWake `
        -Trigger $gatWake -Settings $cfgWake -RunLevel Limited `
        -Description "Acorda o PC 3 min antes da oracao ($periodo)" | Out-Null
    Write-Host ("Despertador: {0,-18} -> {1}" -f $nomeWake, $wake) -ForegroundColor DarkCyan

    # ---------- 2) Tarefa de ENVIO (no horario) ----------
    Remove-Se-Existe $nome
    $acao    = New-ScheduledTaskAction -Execute $Python `
                   -Argument "`"$Script`" $periodo" -WorkingDirectory $Pasta
    $gatilho = New-ScheduledTaskTrigger -Daily -At $hora
    # WakeToRun tambem aqui, como garantia; StartWhenAvailable recupera se
    # o PC estava desligado.
    $cfg     = New-ScheduledTaskSettingsSet -WakeToRun -StartWhenAvailable `
                   -DontStopOnIdleEnd -ExecutionTimeLimit (New-TimeSpan -Minutes 15)
    # IMPORTANTE: o Agendador roda tarefas em prioridade 7 (BELOW_NORMAL) por
    # padrao, o que deixa o Chromium/WhatsApp Web MUITO lento ao abrir (o login
    # chegava a estourar 180s). Forcamos prioridade 4 (acima do Normal) para o
    # navegador ter CPU suficiente — a escala e invertida (0=maxima, 10=minima).
    $cfg.Priority = 4
    Register-ScheduledTask -TaskName $nome -Action $acao -Trigger $gatilho `
        -Settings $cfg -RunLevel Limited `
        -Description "Envio automatico da oracao ($periodo) - Click To Pray" | Out-Null
    Write-Host ("Envio:       {0,-18} -> {1} ({2})" -f $nome, $hora, $periodo) -ForegroundColor Green
}

Write-Host "`nPronto! Despertadores (05:57/11:57/17:57) + envios (06:00/12:00/18:00)." -ForegroundColor Cyan
Write-Host "Veja/edite em: taskschd.msc" -ForegroundColor Cyan
Write-Host "" 
Write-Host "FALTA VOCE FAZER (uma vez), para a tela ficar desbloqueada ao acordar:" -ForegroundColor Yellow
Write-Host "  Configuracoes > Contas > Opcoes de entrada >" -ForegroundColor Yellow
Write-Host "  'Se voce esteve ausente, quando o Windows deve exigir login?' = Nunca" -ForegroundColor Yellow
Write-Host "Tambem garanta que a energia permite despertar por tarefa agendada:" -ForegroundColor Yellow
Write-Host "  Opcoes de Energia > alterar config do plano > config avancadas >" -ForegroundColor Yellow
Write-Host "  Suspensao > 'Permitir temporizadores de ativacao' = Habilitado" -ForegroundColor Yellow
