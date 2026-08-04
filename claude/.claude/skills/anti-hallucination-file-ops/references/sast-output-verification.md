# SAST Output Verification Methodology

## Problem

Ferramentas SAST produzem WARNINGS, não VULNERABILIDADES CONFIRMADAS.
Reportar contagem de warnings como contagem de vulnerabilidades é uma
forma de alucinação por proxy — confia-se no output da ferramenta sem
verificar contra o código fonte.

## Case Study: PDChecker on 5 fabric-samples chaincodes (Jun 2026)

PDChecker reportou 210 warnings. Claims iniciais de "4-5 vulnerabilidades
confirmadas" colapsaram para 1 após verificação:

| Claim | Linhas | PDChecker | Após read_file | Razão |
|-------|--------|-----------|----------------|-------|
| privacy-arg | secured:496,506 | VULN | RISCO DESIGN | `PutPrivateData()` é legítimo; dado privado em args regulares |
| privacy-ret | auction:301,316 | VULN | **CONFIRMADO** | `transientBidJSON` em `fmt.Errorf` — lance selado vaza |
| privacy-br | auction:354 | VULN | FP | `bidInput.Buyer != clientID` é autorização legítima |
| phantom-read | secured:144 | RISCO | FP | `GetHistoryForKey` é query read-only, sem risco transacional |
| math-overflow | ERC-1155, auction, UTXO | RISCO | RISCO LATENTE | `++`/`+` sem check — real mas improvável |
| unchecked-param | todos (134x) | WARNING | FP SISTEMÁTICO | Regra sinaliza TODO parâmetro |
| chaincode-pointer | todos (54x) | WARNING | FP SISTEMÁTICO | `&` e `*` são idiomáticos em Go |

Taxa de FP em claims de alta severidade: **4/5 (80%)**.

## Methodology

Para CADA warning de SAST que se pretende reportar como vulnerabilidade:

1. `read_file` da linha exata apontada pela ferramenta
2. Ler 10 linhas de contexto antes e depois
3. Classificar como:
   - **CONFIRMADO**: a vulnerabilidade é real e explorável
   - **RISCO DE DESIGN**: padrão frágil mas não exploitable no contexto
   - **RISCO LATENTE**: condição teórica, improvável em uso normal
   - **FALSO POSITIVO**: warning não corresponde a risco real
4. Documentar a justificativa com referência à linha de código
5. NUNCA reportar contagem de vulnerabilidades sem esta verificação

## When This Matters Most

- Ferramentas com regras não-calibradas (PDChecker: TNR=1.2%)
- Ferramentas desenvolvidas para contexto diferente (gosec para Go geral → chaincode)
- Regras genéricas aplicadas a domínio específico (unchecked-parameter: >95% FP)
- Qualquer ferramenta executada pela primeira vez em novo dataset

## Related: Tool Trustworthiness Hierarchy

| Nível | Evidência | Confiança |
|-------|-----------|-----------|
| Código fonte (read_file) | Máxima | 100% |
| Compilação (go build) | Alta | 99% |
| SAST com verificação manual | Moderada | 70-90% |
| SAST sem verificação | Baixa | 10-30% |
| Documentação/README | Muito baixa | 5-20% |
