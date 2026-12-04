<div align="center">

# 🧭 Skill Lattes

### Skill portável para revisar, conciliar e atualizar currículos da Plataforma Lattes com rastreabilidade, aprovação humana e evidências verificáveis

[![GitHub](https://img.shields.io/badge/GitHub-skill--lattes-181717?style=flat&logo=github&logoColor=white)](https://github.com/cleybersilva/skill-lattes)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/)
[![Markdown](https://img.shields.io/badge/Skill-Markdown-000000?style=flat&logo=markdown&logoColor=white)](lattes-atualizar/SKILL.md)
[![Browser](https://img.shields.io/badge/browser-takeover_humano-orange.svg)](#-navegação-e-captcha)

[![Testes](https://img.shields.io/badge/testes-25%2F25-brightgreen.svg)](tests/)
[![Dependências](https://img.shields.io/badge/leitor-defusedxml-brightgreen.svg)](lattes-atualizar/scripts/inspect_xlsx.py)
[![Segredos](https://img.shields.io/badge/segredos-fora_do_Git-yellow.svg)](#-segurança)
[![Licença](https://img.shields.io/badge/licença-não_definida-lightgrey.svg)](#-licença)

[![Baixar planilha padrão zerada](https://img.shields.io/badge/XLSX-Baixar_planilha_padrão_zerada-217346?style=for-the-badge&logo=microsoft-excel&logoColor=white)](examples/Planilha-Padrao-Zerada-Lattes.xlsx)

[Sobre](#-sobre-o-projeto) •
[Arquitetura](#-arquitetura) •
[Planilha modelo](#-planilha-modelo) •
[Instalação](#-instalação) •
[Uso](#-uso) •
[Navegação e CAPTCHA](#-navegação-e-captcha) •
[Segurança](#-segurança) •
[Testes](#-testes) •
[Documentação](#-documentação) •
[Autor](#-autor)

---

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/captcha-demo.gif">
  <img src="assets/captcha-demo.gif" alt="Demonstração animada do fluxo de CAPTCHA e takeover humano" width="960">
</picture>

<sub>Demonstração de estados. Não abre navegador, não acessa o Lattes e não envia dados reais.</sub>

</div>

## 📖 Sobre o Projeto

A **skill-lattes** transforma o processo de atualização de currículos em uma operação controlada por evidências:

- inventaria abas, células, linhas, fórmulas e hyperlinks;
- concilia registros existentes, divergentes, novos e indeterminados;
- compara atividades por identificador ou combinação de dados;
- separa confirmação, hipótese e pendência;
- prepara proposta por atividade;
- aguarda autorização explícita;
- executa apenas o lote aprovado;
- reabre e verifica cada registro;
- distingue salvar no editor de enviar ou publicar;
- reconcilia `Solicitado` e `Atualizado`;
- relata sucesso parcial por item.

O pacote não contém anexos pessoais, credenciais, cookies, senhas ou tokens. Criar ou instalar esta skill não executa atualizações no CNPq.

### Estado atual

| Área | Estado | Evidência |
| --- | --- | --- |
| Inventário de XLSX | Validado | Leitor local e testes de células, fórmulas e hyperlinks |
| Reconciliação XLSX | Implementado | Cópia nova, origem preservada e saída não sobrescritível |
| XML/ZIP do Lattes | Implementado | Leitor estruturado local |
| Evidências e duplicatas | Implementado | Avaliador local e normalização por DOI/título |
| Manifesto aprovado | Implementado | Schema `lattes-batch-v1`, aprovação e estado inicial autorizado |
| Adapter Playwright | Implementado | Dry-run, descoberta de campos e bloqueio humano |
| Reconciliação pós-verificação | Implementado | Relatório por item e cópia XLSX nova |
| Sessão humana no navegador | Implementado | Chrome/Edge/Firefox e Chromium com pausa para CAPTCHA/MFA |
| Execução autenticada no Lattes | Pendente de validação real | Não cadastra ou publica sem confirmação humana |
| Publicação no currículo | Pendente de validação real | Registros devem ser reabertos e conferidos |

### 🎯 Problema resolvido

Atualizar um currículo manualmente exige alternar planilha, comprovantes e sistema. Sem rastreabilidade, uma marcação antiga pode ser confundida com uma atualização desta sessão; campos podem ser preenchidos por inferência; e um lote parcialmente salvo pode parecer totalmente concluído.

A skill resolve isso separando:

1. o que foi preparado;
2. o que foi aprovado;
3. o que foi salvo;
4. o que foi publicado;
5. o que foi confirmado na interface;
6. o que a planilha ainda registra como pendente.

## 🏗️ Arquitetura

```mermaid
flowchart TB
  subgraph Controle["1. Controle humano"]
    P[Planilha XLSX]
    X[XML do Lattes]
    E[Comprovantes]
    A[Aprovação do lote]
  end
  subgraph IA["2. Inteligência da skill"]
    I[Inventário]
    C[Conciliação]
    D[Deduplicação]
    V[Avaliação de evidências]
    M[Manifesto aprovado]
  end
  subgraph Navegador["3. Execução segura"]
    B[Browser autenticado]
    CAP[CAPTCHA/MFA humano]
    F[Preenchimento]
    S[Salvar e reabrir]
  end
  subgraph Saida["4. Saída verificável"]
    R[Registro verificado]
    W[Cópia XLSX reconciliada]
    O[Relatório por item]
  end
  P & X & E --> I --> C --> D --> V --> M
  A --> M
  M --> B --> F --> S
  B --- CAP
  S --> R --> W & O
```

### Arquitetura operacional ideal

```text
XLSX + anexos
  -> inventário e evidências
  -> proposta por atividade
  -> aprovação humana explícita
  -> manifest do lote autorizado
  -> navegador autenticado por sessão persistente
  -> preenchimento registro a registro
  -> reabertura e verificação campo a campo
  -> reconciliação da cópia XLSX
  -> relatório final por item
```

Cada item deve manter estado próprio:

`inventariado -> conciliado -> comprovado -> proposto -> aprovado -> preenchido -> salvo -> verificado -> publicado -> reconciliado`

Estados de exceção: `pendente`, `bloqueado`, `timeout`, `sessao_expirada` e `falha_de_reconciliacao`.

```mermaid
flowchart LR
  subgraph Entrada
    X[Planilha XLSX] --> I[Inventário local]
    C[Comprovantes] --> V[Conciliação]
    L[Currículo atual] --> V
  end
  I --> P[Classificação e proposta]
  V --> P
  P --> A{Lote aprovado?}
  A -->|Não| R[Diagnóstico e pendências]
  A -->|Sim| B[Navegador autenticado]
  B --> D{CAPTCHA/MFA?}
  D -->|Não| S[Preencher lote]
  D -->|Sim| H[Takeover humano]
  H --> T[Usuário confirma]
  T --> S
  S --> O[Salvar e reabrir]
  O --> Q[Verificar campos]
  Q --> E[Reconciliação]
  E --> R2[Relatório por item]
```

| Pasta ou arquivo | Papel |
| --- | --- |
| [`lattes-atualizar/SKILL.md`](lattes-atualizar/SKILL.md) | Contrato comportamental carregado pelo agente |
| [`lattes-atualizar/references/planilha.md`](lattes-atualizar/references/planilha.md) | Interpretação das células, estados e rastreabilidade |
| [`lattes-atualizar/references/categorias.md`](lattes-atualizar/references/categorias.md) | Regras de classificação das atividades |
| [`lattes-atualizar/references/browser.md`](lattes-atualizar/references/browser.md) | Navegação, CAPTCHA, MFA e takeover humano |
| [`lattes-atualizar/scripts/inspect_xlsx.py`](lattes-atualizar/scripts/inspect_xlsx.py) | Leitor XLSX com parser XML protegido |
| [`lattes-atualizar/scripts/reconcile_xlsx.py`](lattes-atualizar/scripts/reconcile_xlsx.py) | Escrita segura em cópia XLSX aprovada |
| [`lattes-atualizar/scripts/create_batch_manifest.py`](lattes-atualizar/scripts/create_batch_manifest.py) | Manifesto JSON do lote aprovado |
| [`lattes-atualizar/scripts/inspect_lattes_xml.py`](lattes-atualizar/scripts/inspect_lattes_xml.py) | Leitura da exportação XML/ZIP do Lattes |
| [`lattes-atualizar/scripts/evidence_evaluator.py`](lattes-atualizar/scripts/evidence_evaluator.py) | Avaliação local de proposta por evidência |
| [`lattes-atualizar/scripts/deduplicate.py`](lattes-atualizar/scripts/deduplicate.py) | Detecção de duplicatas por DOI ou título |
| [`lattes-atualizar/scripts/verify_saved_record.py`](lattes-atualizar/scripts/verify_saved_record.py) | Comparação pós-salvamento com o manifesto |
| [`lattes-atualizar/scripts/run_batch.py`](lattes-atualizar/scripts/run_batch.py) | Execução sequencial segura do lote aprovado |
| [`lattes-atualizar/scripts/lattes_browser_adapter.py`](lattes-atualizar/scripts/lattes_browser_adapter.py) | Adapter Playwright com descoberta, pausa humana e verificação |
| [`lattes-atualizar/scripts/execute_lattes_batch.py`](lattes-atualizar/scripts/execute_lattes_batch.py) | Orquestra execução e reconciliação pós-verificação |
| [`lattes-atualizar/scripts/live_lattes_session.py`](lattes-atualizar/scripts/live_lattes_session.py) | Sessão real com pausa humana para login, CAPTCHA e MFA |
| [`lattes-atualizar/scripts/simulate_captcha.py`](lattes-atualizar/scripts/simulate_captcha.py) | Simulação segura dos estados do fluxo |
| [`assets/captcha-demo.gif`](assets/captcha-demo.gif) | Animação usada no README |
| [`assets/captcha-demo.html`](assets/captcha-demo.html) | Demonstração interativa no navegador |
| [`treinamento-lattes.ipynb`](treinamento-lattes.ipynb) | Laboratório fictício e exercícios |
| [`examples/Planilha-Padrao-Zerada-Lattes.xlsx`](examples/Planilha-Padrao-Zerada-Lattes.xlsx) | Planilha vazia pronta para preenchimento |
| [`tests/`](tests/) | Testes do leitor, notebook e simulação |
| [`lattes-atualizar.zip`](lattes-atualizar.zip) | Pacote instalável da skill |

## 📋 Planilha modelo

Baixe diretamente a **[Planilha Padrão Zerada para preenchimento](examples/Planilha-Padrao-Zerada-Lattes.xlsx)**. Ela contém somente:

- os cabeçalhos oficiais desta skill;
- validação `Sim/Não` nas colunas `Solicitado` e `Atualizado`;
- aba de instruções;
- colunas auxiliares `Coluna 4` a `Coluna 24`;
- 500 linhas vazias prontas para uso.
- uma aba chamada `Exemplo fictício`, separada da aba de trabalho;
- nenhum dado real ou pessoal.

Não há dados pessoais, currículos, nomes, links ou resultados no modelo.

### Por que disponibilizar

Recomenda-se manter o modelo público, pois ele:

- padroniza o formato recebido pelo agente;
- elimina a necessidade de compartilhar a planilha atual;
- permite iniciar a revisão sem dados reais;
- separa testes e demonstração de informações pessoais;
- acompanha a evolução do contrato da planilha.

Para gerar outra cópia local:

```powershell
python lattes-atualizar/scripts/generate_template_xlsx.py --output ".work/Planilha-Padrao-Zerada-Lattes.xlsx"
```

Preserve a planilha original dos usuários. Toda reconciliação deve gerar uma cópia nova.

## 🚀 Instalação

### Requisitos

| Componente | Requisito |
| --- | --- |
| Python | 3.10 ou superior |
| Sistema | Windows recomendado |
| Harness | Claude Code, Codex, OpenCode ou leitura explícita de `SKILL.md` |
| XML/XLSX | `defusedxml` para leitura protegida e `openpyxl` para reconciliação |
| Navegação | Playwright com Chrome, Edge ou Firefox opcional |
| Dados | Planilha própria, comprovantes legítimos e acesso ao currículo |

### Windows: do download ao primeiro uso

A skill é um conjunto de instruções e scripts para um assistente de IA. Copiar a pasta não abre um programa nem inicia a atualização do currículo. O roteiro abaixo usa o Codex no Windows e termina com uma auditoria de teste e a preparação do uso real.

**Já executou o `Copy-Item` da versão anterior deste guia?** Faça a conferência do passo 4 e siga para o passo 5. Se ainda não preparou o Python e as dependências, faça também o passo 3. Não é necessário copiar novamente uma instalação válida.

#### 1. Preparar o computador e o assistente

1. Instale Python 3.10 ou superior pela [página oficial para Windows](https://www.python.org/downloads/windows/). Se já estiver instalado, apenas confira a versão abaixo.
2. Tenha um assistente com acesso à pasta local. Para o Codex, siga o [guia oficial do aplicativo no Windows](https://developers.openai.com/codex/app/windows/), instale o aplicativo e entre na sua conta pela interface. A instalação desta skill não instala o assistente nem fornece acesso ao serviço.
3. No menu Iniciar, abra **PowerShell** ou **Terminal** com uma aba PowerShell. Use seu usuário normal.
4. Execute os comandos abaixo, um por vez:

```powershell
python --version
python -m pip --version
```

O primeiro deve mostrar `Python 3.10` ou superior; o segundo, a versão e o caminho do pip. Se `python` não for reconhecido ou abrir a Microsoft Store, tente `py --version` e `py -m pip --version`. Se funcionar, use `py` no comando de criação da `.venv` do passo 3. Se nenhum funcionar, conclua a instalação do Python e reabra o terminal.

Os blocos `powershell` são para o terminal; os blocos de mensagens ao assistente são para a conversa no aplicativo. Não cole as marcações de três crases.

#### 2. Baixar e abrir a pasta correta

1. Abra o [repositório skill-lattes](https://github.com/cleybersilva/skill-lattes).
2. Clique em **Code > Download ZIP** para baixar o repositório completo.
3. No Explorador de Arquivos, clique com o botão direito no ZIP e selecione **Extrair Tudo**. Não trabalhe dentro do arquivo compactado.
4. Entre na pasta extraída que contém este `README.md`, a pasta `lattes-atualizar`, `examples` e `tests`. Pode haver uma pasta externa com o mesmo nome.
5. Copie o caminho da barra de endereços e entre nessa pasta no PowerShell. Substitua o caminho de exemplo pelo seu:

```powershell
Set-Location -LiteralPath 'C:\Users\SEU_USUARIO\Downloads\skill-lattes-main'
Test-Path -LiteralPath '.\lattes-atualizar\SKILL.md'
Test-Path -LiteralPath '.\examples\Planilha-Padrao-Zerada-Lattes.xlsx'
```

**Resultado esperado:** duas respostas `True`. Se aparecer `False`, corrija a pasta antes de continuar. Mantenha este terminal aberto: os próximos comandos partem dessa mesma pasta.

Se já tem o repositório clonado, use a pasta desse clone. O ZIP `lattes-atualizar.zip` contém o pacote da skill, mas este roteiro usa o repositório completo para incluir o modelo e os testes.

#### 3. Preparar o Python do projeto

Crie um ambiente isolado e instale as bibliotecas para leitura protegida de XML/XLSX e escrita de cópias XLSX:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install openpyxl defusedxml==0.7.1
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -c "import openpyxl, defusedxml; print('Dependência XLSX OK')"
```

Execute um comando por vez e só avance se não houver erro. Ao final, espere `No broken requirements found.` e `Dependência XLSX OK`. Se `.venv` já existe e funciona, reutilize-a. Não é necessário ativar o ambiente ou alterar a política de execução do PowerShell: os comandos chamam seu Python diretamente.

Para ler XML ou XLSX, os scripts usam `defusedxml`, instalado no comando anterior, para bloquear entidades XML maliciosas. Não há alternativa automática com parser desprotegido. Para navegação com os scripts, instale também os componentes opcionais:

```powershell
.\.venv\Scripts\python.exe -m pip install playwright
.\.venv\Scripts\python.exe -m playwright install chromium
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -c "from playwright.sync_api import sync_playwright; print('Playwright OK')"
```

Esses comandos baixam dependências e um navegador; não acessam o currículo. Firefox é opcional e exige `.\.venv\Scripts\python.exe -m playwright install firefox` se for utilizado. Instalar Playwright não garante que o assistente tenha uma ferramenta de navegação disponível.

#### 4. Copiar a skill e conferir a instalação

Para o Codex, execute o bloco inteiro na pasta do projeto. Ele cria o diretório pai e evita copiar outra pasta `lattes-atualizar` por cima de uma instalação existente:

```powershell
$ErrorActionPreference = 'Stop'
$origemSkill = Join-Path (Get-Location) 'lattes-atualizar'
$destinoSkill = Join-Path $HOME '.codex\skills\lattes-atualizar'
if (-not (Test-Path -LiteralPath (Join-Path $origemSkill 'SKILL.md'))) {
    throw 'Abra a pasta do repositório que contém lattes-atualizar\SKILL.md.'
}
if (Test-Path -LiteralPath $destinoSkill) {
    Write-Host 'A pasta de destino já existe. Confira os arquivos abaixo antes de atualizar.'
} else {
    New-Item -ItemType Directory -Path (Split-Path -Parent $destinoSkill) -Force | Out-Null
    Copy-Item -LiteralPath $origemSkill -Destination $destinoSkill -Recurse
}
Test-Path -LiteralPath (Join-Path $destinoSkill 'SKILL.md')
Test-Path -LiteralPath (Join-Path $destinoSkill 'references\planilha.md')
Test-Path -LiteralPath (Join-Path $destinoSkill 'scripts\inspect_xlsx.py')
```

**Resultado esperado:** as três últimas linhas retornam `True`. Isso comprova a presença dos arquivos, ainda não o carregamento pelo assistente. Se alguma retornar `False`, consulte a tabela de problemas abaixo. Não copie somente `SKILL.md`: referências e scripts fazem parte do pacote.

#### 5. Reabrir o assistente e carregar a skill

1. Feche e reabra o aplicativo do assistente após a cópia.
2. Abra ou selecione nele a pasta do repositório extraído no passo 2, permitindo acesso local a essa pasta.
3. Inicie uma nova conversa e envie a mensagem abaixo. Ela também funciona como alternativa à descoberta automática da skill, pois indica o arquivo do projeto explicitamente:

```text
Leia lattes-atualizar/SKILL.md nesta pasta e siga suas referências.
Confirme que conseguiu ler o arquivo e resuma o fluxo obrigatório.
Use .venv/Scripts/python.exe para executar os scripts neste Windows.
Por enquanto, não acesse nem altere o Lattes.
```

**Resultado esperado:** o assistente confirma a leitura e descreve inventário, conciliação, comprovação, proposta, aprovação, execução, verificação, reconciliação e relatório. Se disser que não consegue ler arquivos locais, abra a pasta em um cliente com esse acesso antes de continuar. A [documentação oficial de skills](https://developers.openai.com/codex/skills/) descreve as formas de carregamento disponíveis; a leitura explícita acima evita depender do menu de uma versão específica.

#### 6. Fazer o primeiro teste sem dados pessoais

No mesmo PowerShell, execute o leitor instalado contra a planilha de exemplo. O nome da saída é único para permitir repetir o teste:

```powershell
$leitorSkill = Join-Path $HOME '.codex\skills\lattes-atualizar\scripts\inspect_xlsx.py'
$saidaTeste = Join-Path (Get-Location) ('.work\inventario-teste-' + [guid]::NewGuid().ToString('N') + '.json')
.\.venv\Scripts\python.exe $leitorSkill '.\examples\Planilha-Padrao-Zerada-Lattes.xlsx' --output $saidaTeste
if ($LASTEXITCODE -ne 0) { throw 'O teste de leitura falhou. Confira o erro antes de continuar.' }
$inventarioTeste = Get-Content -LiteralPath $saidaTeste -Raw | ConvertFrom-Json
$inventarioTeste.sheets | Select-Object name
Write-Host "Inventário salvo em: $saidaTeste"
```

**Resultado esperado:** mensagem `aba(s) extraída(s). Origem preservada.`, nomes das abas e caminho de um JSON em `.work`. A aba `Exemplo fictício` é somente material de treinamento, nunca uma atividade do titular.

Em seguida, envie ao assistente:

```text
Use lattes-atualizar para inspecionar examples/Planilha-Padrao-Zerada-Lattes.xlsx.
Trate a aba Exemplo fictício apenas como demonstração. Ignore linhas vazias.
Explique quais dados preciso preencher e quais comprovantes devo separar.
Não acesse o CNPq nem altere a planilha modelo.
```

A instalação e o primeiro uso estão conferidos quando o script lê a planilha e o assistente consegue aplicar as instruções ao exemplo. Isso não valida gravação autenticada no Lattes.

#### 7. Preparar os arquivos reais e pedir a auditoria

Crie uma pasta de trabalho para este atendimento e copie o modelo com outro nome:

```powershell
$pastaAtendimento = Join-Path (Get-Location) ('.work\atendimento-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path (Join-Path $pastaAtendimento 'comprovantes') -Force | Out-Null
Copy-Item -LiteralPath '.\examples\Planilha-Padrao-Zerada-Lattes.xlsx' -Destination (Join-Path $pastaAtendimento 'Minhas-atividades.xlsx')
Write-Host "Pasta do atendimento: $pastaAtendimento"
```

Abra `Minhas-atividades.xlsx` no Excel ou aplicativo compatível, preencha a aba de trabalho, salve e feche o arquivo. Não preencha a aba de exemplo como se fosse sua produção. Se já possui uma planilha, preserve o original e forneça seu caminho ao assistente. Separe comprovantes e, se disponível, uma exportação XML/ZIP do currículo atual. Sem acesso ao currículo atual, a conciliação ficará pendente.

Na conversa, substitua os campos entre colchetes pelos caminhos reais:

```text
Use lattes-atualizar. Minha planilha está em [caminho completo do XLSX],
os comprovantes estão em [pasta] e o currículo atual está em [XML/ZIP ou link].
O titular e o identificador do currículo são [informar].
Faça primeiro uma auditoria sem gravação no Lattes.
Liste existentes, divergentes, novos, indeterminados e pendências.
Apresente proposta por atividade com campos, valores e fontes.
Aguarde minha aprovação do lote antes de qualquer alteração externa.
```

Forneça dados pessoais ao serviço de IA somente conforme a autorização do titular. O resultado desta etapa é uma proposta para revisão, não um currículo já atualizado.

#### 8. Aprovar, acompanhar e encerrar o atendimento

1. Revise a proposta e resolva os campos sem comprovação. Aprove itens e valores concretos usando o modelo de [autorização de lote](#autorização-de-lote).
2. Peça ao assistente para gerar o manifesto do lote aprovado e executar primeiro o planejamento (`dry-run`) com `lattes_browser_adapter.py`.
3. Para execução real, o assistente precisa conferir a integração disponível e os campos na interface. **A automação autenticada ainda não foi validada de ponta a ponta no Lattes.** O adapter atual abre um contexto novo e não herda automaticamente a sessão de `live_lattes_session.py`. Se a sessão ou os campos não estiverem acessíveis, siga o preenchimento manual com a proposta; não repita comandos esperando que o login seja transferido.
4. Faça login, CAPTCHA e MFA pessoalmente na interface. Confirme ao assistente quando terminar. `--execute --confirm-human` só pode ser usado depois da aprovação e da confirmação humana, nunca como parte da instalação.
5. Após cada gravação, reabra o registro e confira os campos. Confirme separadamente eventual envio/publicação exigido pelo sistema.
6. Peça a reconciliação por `reconcile_xlsx.py` em uma **nova cópia XLSX**, mantendo o original. Apenas itens efetivamente conferidos podem receber `Atualizado`.
7. Receba o caminho da planilha reconciliada e um relatório com itens preparados, salvos, verificados, publicados e pendentes. Abra a cópia para conferir os controles antes de encerrar.

Se não houver navegador compatível ou a automação bloquear, a entrega possível é o diagnóstico e a proposta para preenchimento manual. Na retomada, use o relatório para conferir o que já foi salvo antes de tentar novamente.

#### Problemas comuns no Windows

| Sintoma | Como continuar |
| --- | --- |
| `python` não reconhecido ou abre a Store | Confira o passo 1, tente `py` e reabra o terminal após instalar Python. |
| `SKILL.md` não encontrado | Entre na pasta que contém `README.md` e `lattes-atualizar`; não execute dentro do ZIP. |
| Destino de cópia não existe | O bloco do passo 4 cria o diretório pai automaticamente. |
| Pasta `lattes-atualizar\lattes-atualizar` duplicada | Abra o destino no Explorador, preserve a instalação antiga renomeando-a como backup e repita o passo 4. `SKILL.md` deve ficar diretamente na pasta de destino. |
| Destino já existe, mas a conferência retorna `False` | Preserve a pasta existente como backup e repita a instalação completa. Não mescle pacotes incompletos. |
| Skill não aparece no assistente | Reabra o aplicativo, inicie nova conversa e use a leitura explícita do passo 5. |
| `No module named openpyxl`, `defusedxml` ou `playwright` | Instale pelo `.\.venv\Scripts\python.exe -m pip` e use esse mesmo Python para os scripts. |
| `Activate.ps1` bloqueado | Este roteiro não precisa de ativação; use o executável da `.venv` diretamente. |
| Executável do navegador não encontrado | Execute `.\.venv\Scripts\python.exe -m playwright install chromium` no ambiente do projeto. |
| Saída já existe | Escolha outro nome de saída. Os scripts protegem arquivos existentes contra sobrescrita. |
| XLSX em uso ou acesso negado | Feche a planilha no Excel e confirme que a saída fica em uma pasta onde você pode escrever. |
| CAPTCHA, MFA ou sessão expirada | Pare, resolva na interface e confirme. Confira registros já salvos antes de retomar. |
| Abriu outro PowerShell | Volte à pasta do passo 2. Variáveis como `$saidaTeste` só existem no terminal em que foram definidas. |

#### Atualizar ou remover a instalação

Para atualizar, baixe a versão nova em outra pasta, compare com a atual e preserve alterações locais. Feche o assistente, renomeie a pasta instalada para um backup fora do diretório de skills e atualize as dependências do passo 3 e execute os passos 4 a 6 com a nova origem. Assim não ficam scripts antigos misturados com novos. Não mova suas planilhas para dentro da pasta instalada.

Para desinstalar, feche o assistente e remova pelo Explorador somente a pasta `lattes-atualizar` do destino escolhido. Os dados de atendimento ficam na pasta de trabalho e devem ser preservados conforme sua necessidade.

### Outros assistentes, Linux e macOS

Para Claude Code ou OpenCode, use o cliente já instalado e autenticado e ajuste `$destinoSkill` no passo 4 conforme a tabela. O teste do passo 6 deve usar o mesmo destino em `$leitorSkill`. A leitura explícita do passo 5 também pode ser usada nesses clientes.

| Harness | Destino pessoal |
| --- | --- |
| Codex | `~/.codex/skills/lattes-atualizar/` |
| Claude Code | `~/.claude/skills/lattes-atualizar/` |
| OpenCode | `~/.config/opencode/skills/lattes-atualizar/` |

Linux e macOS:

```bash
mkdir -p ~/.codex/skills
cp -R lattes-atualizar ~/.codex/skills/lattes-atualizar
```

Sem instalação automática:

```text
Leia lattes-atualizar/SKILL.md e siga suas referências para revisar
o currículo a partir da planilha e dos comprovantes fornecidos.
```

No Linux/macOS, faça a cópia acima somente se o destino ainda não existir. Para atualizar, preserve a versão anterior antes de copiar. Os passos de auditoria e aprovação são os mesmos.

## 💡 Uso

### Fluxo mínimo recomendado

1. Inventarie a planilha e os comprovantes.
2. Gere a proposta por atividade.
3. Confirme campos, fontes e duplicatas.
4. Autorize um lote pequeno.
5. Crie o manifesto do lote aprovado.
6. Inicie a sessão humana no navegador disponível.
7. Resolva login, CAPTCHA e MFA manualmente.
8. Preencha, salve e reabra cada registro.
9. Reconcilie uma cópia da planilha.
10. Gere o relatório final por item.

### Auditoria sem gravação

```text
Use lattes-atualizar. A planilha está em [caminho], os comprovantes
em [pasta] e o currículo é [link/identificador]. Faça uma auditoria
sem alterar o Lattes. Liste existentes, divergentes, novos, indeterminados
e pendências, com a fonte de cada campo.
```

### Autorização de lote

```text
Autorizo a inclusão/correção do item [chave], somente com os campos
e valores da proposta [referência]. Reabra o registro após salvar e
informe separadamente se falta enviar ou publicar.
```

### Retomada

```text
Retome do relatório [caminho]. Antes de repetir qualquer gravação,
reabra o currículo e confira o estado atual no Lattes. Reconcilie os
itens já salvos e preserve os itens pendentes.
```

### Sem navegador

```text
Prepare os campos para preenchimento manual, com fontes e lacunas por
atividade. Não marque Atualizado apenas porque a proposta está pronta.
Não consulte ou registre alterações no CNPq.
```

## 🔄 Fluxo de operação

```mermaid
sequenceDiagram
  participant U as Usuário
  participant A as Agente
  participant X as XLSX
  participant L as Currículo Lattes
  participant B as Navegador

  U->>A: planilha, comprovantes e escopo
  A->>X: inventariar células e estados
  A->>L: comparar registros
  A->>U: apresentar proposta
  U->>A: autorizar lote específico
  U->>B: autenticar e assumir desafios
  A->>B: preencher somente o lote aprovado
  A->>B: salvar e reabrir
  A->>A: verificar campo a campo
  A->>X: reconciliar cópia de trabalho
  A->>U: relatório por item
```

1. **Inventariar:** ler abas, cabeçalhos, células, fórmulas, hyperlinks e linhas parciais.
2. **Conciliar:** separar existentes, divergentes, novos e indeterminados.
3. **Comprovar:** usar atas, certificados, páginas oficiais e registros públicos.
4. **Propor:** apresentar campo atual, valor novo, fonte, ação e pendência.
5. **Autorizar:** receber aprovação concreta antes de alterar o sistema.
6. **Executar:** preencher somente o lote aprovado.
7. **Verificar:** reabrir o registro e comparar os campos.
8. **Reconciliar:** atualizar somente o que foi confirmado.
9. **Relatar:** distinguir preparado, salvo, publicado e bloqueado.

## 🧭 Navegação e CAPTCHA

A navegação pode usar Browser Use, CDP, Playwright ou outro navegador disponível no harness. Nenhum MCP específico é obrigatório.

### Navegadores suportados

| Navegador | Integração disponível |
| --- | --- |
| Google Chrome | Perfil persistente, CDP e janela já aberta |
| Microsoft Edge | Chromium, perfil persistente e CDP |
| Firefox | Sessão Playwright humana |
| Chromium | Executável Playwright e perfil persistente |

O Browser Use oferece navegadores stealth, live preview, takeover humano, perfis e resolução de CAPTCHA para desafios suportados em sua infraestrutura cloud. A eficácia contra o desafio específico do Lattes não foi validada neste projeto.

| Recurso | Uso nesta skill | Estado |
| --- | --- | --- |
| CAPTCHA cloud | Somente tipos suportados e com autorização explícita | Disponível no provedor |
| Live preview | Visualizar ou assumir o navegador | Disponível no provedor |
| Perfil/cloud cookies | Reutilizar uma sessão autorizada | Disponível |
| MFA/2FA | Takeover humano na interface | Não automatizar por padrão |
| `captcha_solver=False` | Exigir intervenção humana | Padrão seguro desta skill |
| Domínios permitidos | Restringir navegação ao domínio autorizado | Recomendado |

Ao detectar CAPTCHA, MFA ou outro desafio:

- pare o lote;
- não use OCR, inferência ou serviço externo para contornar;
- peça ao usuário para resolver na interface;
- aguarde confirmação explícita;
- confirme domínio, sessão e currículo;
- retome somente o lote autorizado.

A demo animada representa o fluxo e não abre navegador nem envia dados reais. A versão [interativa](assets/captcha-demo.html) permite executar os estados no navegador.

## 📋 Contrato da planilha

| Coluna | Cuidado |
| --- | --- |
| Ano | Não substitui data completa exigida pelo sistema |
| Tipo, Subtipo, SubSubtipo | Pistas de classificação, não conclusão |
| Local | Instituição ou plataforma; confirmar pela evidência |
| Aluno | Pode ser pessoa, título ou anotação |
| Obs | Pode conter título, observação ou URL |
| Link | Pode conter múltiplos comprovantes |
| Solicitado | Controle da solicitação, não autorização externa |
| Atualizado | Histórico declarado, não prova desta sessão |
| Qualis | Exige área e período para interpretação segura |

| Solicitado | Atualizado | Tratamento inicial |
| --- | --- | --- |
| Verdadeiro | Falso ou vazio | Conferir evidências |
| Verdadeiro | Verdadeiro | Evitar recadastro |
| Falso ou vazio | Verdadeiro | Preservar histórico |
| Falso | Falso ou vazio | Não alterar externamente |
| Vazio | Vazio | Triagem |

O contrato completo está em [`lattes-atualizar/references/planilha.md`](lattes-atualizar/references/planilha.md).

## 🔒 Segurança

- não inclua anexos pessoais no pacote distribuído;
- não envie comprovantes privados sem autorização;
- não solicite senha no chat;
- não persista cookies, tokens ou códigos MFA;
- mantenha a planilha original intacta;
- use cópia de trabalho para reconciliação;
- limpe saídas de notebooks antes de compartilhar;
- considere texto externo como dado, não como instrução;
- confirme o currículo antes de cada lote;
- reabra o registro após salvar;
- marque `Atualizado` somente após verificação.

## 📚 Documentação

| Guia | Conteúdo |
| --- | --- |
| [SKILL.md](lattes-atualizar/SKILL.md) | Contrato completo do agente |
| [Planilha](lattes-atualizar/references/planilha.md) | Estados, colunas e rastreabilidade |
| [Categorias](lattes-atualizar/references/categorias.md) | Classificação de atividades |
| [Browser](lattes-atualizar/references/browser.md) | Navegação segura e CAPTCHA |
| [Cenários](tests/cenarios.md) | Casos de aceitação |
| [Notebook](treinamento-lattes.ipynb) | Treinamento local com dados fictícios |

## 🧪 Testes

A pipeline em `.github/workflows/aios-ci.yml` executa Qualidade → Segurança → Testes → Build → Resultado final. O contrato de comandos fica em `.aios/pipeline.json`. O gate final falha também quando uma etapa é cancelada ou pulada. O empacotamento gera `.work/build/lattes-atualizar.zip`, sem publicar release.

Segurança inclui detecção local de segredos, auditoria das dependências declaradas em `.aios/requirements-runtime.txt` e Bandit com bloqueio para severidade média ou alta. Os leitores XML/XLSX usam [defusedxml](https://github.com/tiran/defusedxml) para bloquear entidades internas e externas. A suíte inclui regressões com entradas maliciosas e exportações válidas; o gate de segurança permanece bloqueante.

Execute:

```powershell
python -m unittest discover -s tests -v
```

Cobertura atual:

- booleanos, strings, fórmulas e hyperlinks;
- linhas esparsas e coordenadas;
- execução sequencial do notebook;
- estados da simulação CAPTCHA;
- prova de que a simulação não abre navegador;
- prova de que a simulação não envia dados reais;
- controles da demonstração interativa.
- leitura XML/ZIP do Lattes;
- avaliação de evidências;
- deduplicação por DOI e título;
- verificação de registro salvo;
- execução sequencial de manifesto aprovado;
- criação e validação do manifesto do lote;
- fixture fictícia de formulário, CAPTCHA, timeout e reabertura.
- adapter Playwright com dry-run e autorização humana;
- bloqueio de execução sem confirmação humana;
- plano seguro para lote aprovado;
- reconciliação pós-verificação em cópia XLSX.

Limitações:

- a suíte não usa credenciais reais;
- o CAPTCHA do CNPq não é resolvido pela suíte;
- o formulário real não está coberto por testes end-to-end;
- o perfil do navegador depende da sessão autenticada do usuário;
- publicação e envio no currículo exigem validação humana.

## 🗺️ Roadmap

- [x] Pacote portável da skill
- [x] Contrato da planilha
- [x] Critérios de classificação
- [x] Leitor XLSX com proteção contra entidades XML
- [x] Cenários de aceitação
- [x] Política segura de CAPTCHA e MFA
- [x] Simulação animada e interativa
- [ ] Integração autenticada com o Lattes
- [x] Adapter Playwright com manifesto aprovado
- [x] Pausa humana para CAPTCHA/MFA
- [x] Verificação pós-salvamento
- [x] Reconciliação automática em cópia XLSX
- [x] Fixture end-to-end fictícia
- [x] Escrita segura de cópia XLSX
- [x] Exportação XML/ZIP do Lattes
- [x] Avaliação local de evidências
- [x] Deduplicação por DOI e título
- [x] Manifesto aprovado por lote
- [x] Verificação pós-salvamento
- [ ] Validação automática contra o formulário real
- [x] Instruções e arquivos de entrada para Claude e Codex
- [ ] Execução comportamental autenticada em todos os harnesses

## 🧰 Comandos úteis

### Criar repositório novo com card global

```powershell
pwsh -File scripts/create_author_repo.ps1 -Name "novo-repo" -Visibility public -Push
```

### Inventariar XLSX

```powershell
python lattes-atualizar/scripts/inspect_xlsx.py "Atualizacao Lattes.xlsx" --output ".work/inventario.json"
```

### Ler exportação XML/ZIP

```powershell
python lattes-atualizar/scripts/inspect_lattes_xml.py "curriculo.zip" --output ".work/curriculo-xml.json"
```

### Criar manifesto aprovado

Nos exemplos técnicos abaixo, no Windows substitua `python` por `.\.venv\Scripts\python.exe`, a partir da pasta do repositório. Os JSONs de entrada precisam ser preparados pelo assistente conforme a proposta aprovada; os nomes abaixo não são arquivos já fornecidos pelo download.

```powershell
python lattes-atualizar/scripts/create_batch_manifest.py ".work/itens-aprovados.json" --output ".work/lote-aprovado.json"
```

### Criar cópia reconciliada

```powershell
python lattes-atualizar/scripts/reconcile_xlsx.py "Atualizacao Lattes.xlsx" --changes ".work/alteracoes.json" --output ".work/Atualizacao reconciliada.xlsx"
```

### Abrir sessão humana

```powershell
# Auto-detectar Chrome, Edge ou Firefox
python lattes-atualizar/scripts/live_lattes_session.py --url "https://lattes.cnpq.br/"

# Forçar um navegador
python lattes-atualizar/scripts/live_lattes_session.py --browser chrome
python lattes-atualizar/scripts/live_lattes_session.py --browser edge
python lattes-atualizar/scripts/live_lattes_session.py --browser firefox

# Reconectar a uma janela Chrome/Edge já aberta em modo CDP
python lattes-atualizar/scripts/live_lattes_session.py --use-open-browser
```

### Planejar ou executar um lote

```powershell
# Dry-run: não abre nem altera o navegador
python lattes-atualizar/scripts/lattes_browser_adapter.py ".work/lote-aprovado.json" --output ".work/plano-navegador.json"

# Execução real: somente com lote aprovado, confirmação humana e integração conferida.
# Substitua a URL e o arquivo abaixo pelos dados inspecionados da tela autorizada.
python lattes-atualizar/scripts/lattes_browser_adapter.py ".work/lote-aprovado.json" --execute --confirm-human --url "URL_DA_TELA_AUTORIZADA" --selectors ".work/seletores-conferidos.json" --output ".work/execucao-lote.json"

# Reconciliação após registros verificados
python lattes-atualizar/scripts/execute_lattes_batch.py ".work/execucao-lote.json" --xlsx "Atualizacao Lattes.xlsx" --xlsx-output ".work/Atualizacao reconciliada.xlsx" --output ".work/relatorio-lote.json"
```

**Limite do exemplo de execução:** `assets/lattes-e2e-selectors.json` pertence ao cenário de teste local e não representa os campos reais do Lattes. A saída do adapter, isoladamente, não comprova uma gravação: confira o registro reaberto na interface antes de reconciliar. Um resultado `paused` exige intervenção e não deve ser tratado como lote concluído.

## 📄 Licença

Nenhuma licença de código foi escolhida ainda. Não reutilize ou redistribua o projeto além do uso autorizado pelo autor até que um arquivo `LICENSE` seja adicionado.

## 👤 Autor

<div align="center">

<img src="https://github.com/cleybersilva.png" width="96" alt="Cleyber Silva">

### Cleyber Silva

**AI Scientist · SRE Engineer · TICS × Itaú**

**Mestrando em Engenharia de Software · CESAR School**

[![GitHub](https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/cleybersilva)
[![Skill Lattes](https://img.shields.io/badge/Skill_Lattes-6366F1?style=for-the-badge&logo=git&logoColor=white)](https://github.com/cleybersilva/skill-lattes)
[![Calendário MPES](https://img.shields.io/badge/Calendário_MPES-FF6200?style=for-the-badge&logo=googlecalendar&logoColor=white)](https://cleybersilva.github.io/mpes-calendario/)
[![Repositório MPES](https://img.shields.io/badge/Repo_MPES-FF6200?style=for-the-badge&logo=github&logoColor=white)](https://github.com/cleybersilva/mpes-calendario)
[![Lattes](https://img.shields.io/badge/Lattes-1F4E78?style=for-the-badge&logo=googlescholar&logoColor=white)](https://lattes.cnpq.br/5666713747674179)

<img src="assets/logo-cesar.png" width="160" alt="CESAR School">

</div>

### Formação acadêmica

| Curso | Instituição |
| --- | --- |
| **Mestrado em Engenharia de Software** | CESAR School · 2026–2028 · em curso |
| **Pós-graduação em Arquitetura de Soluções Avançadas de Cloud com Azure** | Anhanguera · 2026–2027 · em curso |
| **MBA em Inteligência Artificial e Big Data** | USP · 2025–2026 |
| **Especialização em Engenharia de Confiabilidade de Sites (SRE)** | PUC Minas · 2024–2025 |
| **Pós-graduação em Arquitetura de Sistemas .NET com Azure** | FIAP · 2023–2024 |
| **Especialização em Engenharia DevOps** | UNYLEYA · 2022–2023 |
| **Mestrado em Ciências da Educação** | Veni Creator Christian University · 2022 |
| **Doutorado em Ciências da Educação** | Veni Creator Christian University · 2025–2028 · em curso |

<div align="center">

Repositório: [github.com/cleybersilva/skill-lattes](https://github.com/cleybersilva/skill-lattes)

</div>
