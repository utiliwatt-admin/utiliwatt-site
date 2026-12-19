# UtiliWatt — Checklist geral do site

Atualizado em 19 dez 2026 por Cláudio (sessão do site). Este é o documento único de "feito / falta". Eu atualizo a cada entrega, e o GG (Chief of Staff) acompanha por aqui.

Legenda: ✅ feito · ⬜ falta · (quem) = de quem depende

## 1. Front-end do site (fase atual)

- ✅ Home completa: hero com bateria, formulário em 6 passos, animação, carrosséis, sistemas (5 marcas), estações, instalação, opções, passos, incentivos, FAQ, contato
- ✅ 17 páginas de cidade, incluindo Dedham e East Bridgewater (bases)
- ✅ Privacidade, Termos e 404 no mesmo visual
- ✅ Incentivos com os textos da Dot; valores só aparecem quando o status está confirmado
- ✅ Modo "só contato" quando o sistema cai: estado persistente, botão "Try again" que verifica de verdade
- ✅ Espaço de reviews do Google pronto e invisível; aparece sozinho quando houver reviews reais
- ✅ Blog: 6 guias + índice + vitrine na home, com fontes oficiais
- ✅ Comparação com os 10 concorrentes (PDF)
- ✅ Build de produção mantém domínio (CNAME), sitemap e robots
- ✅ Correção: "up to $300/kW" trocado por "$300/kW in most areas" (há cidades com $350 e $400)
- ✅ Instalação com ou sem solar, só onde a casa tem condições (Drayton). O site nunca diz "qualquer casa", e o build bloqueia isso
- ⬜ Dot revisar os textos dos 6 guias (Dot)
- ⬜ Dot rechecar as correções da v25 (modo só contato e incentivos) (Dot)
- ⬜ Teste duplo do GG antes de qualquer publicação (GG)

## 2. Publicação e segurança do código

- ⬜ Acesso de escrita da conta DigUpDOG no repositório utiliwatt-admin/utiliwatt-site. Testado às 18:17: ainda recusado. Convite de colaborador em andamento (GG)
- ⬜ Tirar demo/smart-form.html do repositório público. Aprovado pelo Drayton; sai na próxima publicação (Cláudio, depois do acesso)
- ⬜ Repositório privado. Decisão do Drayton: não quer o código público. Ver nota abaixo (Drayton / GG)
- ⬜ Guardar o código-fonte do site em um repositório privado (utiliwatt-site-src). Às 18:17 ainda não existe. Hoje o código existe só nesta sessão: risco de perda (Drayton/GG cria; Cláudio envia)
- ⬜ Publicar só com: autorização do Drayton + teste duplo do GG + backend no ar

Nota sobre repositório privado:
- Tudo que o navegador recebe (páginas, visual, código do formulário na tela) qualquer visitante consegue ver, com repositório público ou privado.
- O que dá para proteger de verdade é o que roda no servidor: inteligência, regras de cálculo, CRM e banco de dados. Isso fica no backend (Codex), que deve ser privado.
- GitHub Pages em repositório privado exige plano pago do GitHub. É decisão de dinheiro do Drayton.
- Alternativa sem custo: código-fonte num repositório privado e só o site pronto no repositório público.

## 3. Backend (próxima fase, Codex)

Para pôr no ar mais rápido (aprovado pelo Drayton): API mínima de lançamento com 7 endpoints e o formulário curto de 5 passos. Especificação: docs/api/UW-LAUNCH-MIN-API.md

- ✅ Formulário curto pronto no front-end (5 passos, sem estimativa; a equipe dimensiona na visita). Teste 16/16
- ⬜ API mínima: sessão, endereço (sugestão, localização, confirmação), incentivos, programas e envio do pedido com email para a equipe (Codex)
- ✅ Dica do telhado pronta no front-end: API Solar detecta painel → formulário pede confirmação, com crédito "Includes data from Google Maps"
- ✅ Lista de chaves, ideias e lacunas do backend: Drive "BACKEND-STAGE-NEEDS-2026-12-19"
- ⬜ Hospedagem Railway US$5/mês: aprovação de dinheiro (Drayton). Neon grátis (Codex)
- ⬜ Chaves do cofre para o servidor do Codex: SMTP, Telegram (bot + ID do grupo), Twilio, Solar, RentCast (GG)
- ⬜ Decisões: Tracerfy só depois do envio; fim do teste grátis da Solar (~mar/2027); SMS só depois do A2P; IA paga do dossiê (Drayton)
- ⬜ SPF/DKIM/DMARC do utiliwatt.com no GoDaddy (Michael/GG)
- ⬜ Política de Privacidade: fontes de dados de terceiros, com advogado (Dot redige, Drayton aprova)
- ⬜ Endereço de produção da API (UW_API_BASE) e data em que a API fica no ar em staging (Codex)

- ⬜ API v1 conforme a proposta (docs/api/UW-WEB-API-v1-PROPOSAL.md) (Codex)
- ⬜ Campo "dono da casa" (S.own) no contrato (Codex)
- ⬜ GET /content/reviews com cache (Codex)
- ⬜ Reviews do Google: só depois da verificação por vídeo do perfil (Drayton grava). Places API fica para depois
- ⬜ Banco de dados por cidade e programas, checado diariamente (Codex)
- ⬜ Painel, CRM e IA (Codex)
- ⬜ Endereço da API para o build de produção (UW_API_BASE) (Codex)

## 4. Google e reviews

- ✅ Perfil da Empresa criado como área de atendimento, endereço escondido (GG, 19 dez)
- ⬜ Verificação por vídeo, gravada pelo Drayton no local
- ⬜ Recomendação: cadastrar como área de atendimento com endereço escondido; nome, telefone e site iguais aos do site (GG)
- ⬜ Mandar o link público do perfil para ativar "Our reviews on Google" e "Leave a review" (GG → Cláudio)
- ⬜ Depois do perfil verificado: pedir reviews reais aos clientes já atendidos. Sem oferecer nada em troca; Drayton e sócio não avaliam (Drayton)

## 5. Dados do Drayton (por último, como combinado)

- ⬜ Empresa formada: nome legal e registro
- ⬜ Licenças (HIC, CSL, elétrica) e seguro
- ⬜ Ano de fundação
- ⬜ Garantia de mão de obra por escrito
- ⬜ Financiamento. Atenção: sem leasing/aluguel, regra do Drayton
- ⬜ Recebimento do ConnectedSolutions: o cliente recebe direto?
- ⬜ Número real de instalações

## 6. Para lembrar ao Drayton no final

- ⬜ Seção de instalações reais (fotos, cidade, sistema, depoimentos com autorização). Combinado deixar para o final
- ⬜ Segunda rodada do blog para ganhar dos concorrentes: mais guias, por cidade, calendário de publicação
- ⬜ Ranking: o que falta para o 1º lugar (confiança, financiamento, conteúdo)

## Registro de entregas

| Versão | Commit | Data |
|---|---|---|
| v25 | 908bbb1 | 19 dez |
| v26 | 6e7b0aa | 19 dez |
| v27 (correções Dot, só contato, reviews, blog) | 2400c67 | 19 dez |
| Produção: domínio, sitemap, robots | 9371b24 | 19 dez |
| Guia de solar (instalação em casa com solar) | d95955f | 19 dez |
| Trava "qualquer casa" | 118485d | 19 dez |
| Formulário curto para lançamento + especificação da API mínima | 5e3ddee | 19 dez |
| Dica do telhado + caminho do lead na especificação | 7ab78f7 | 19 dez |
| Crédito Google Maps na dica | 8867603 | 19 dez |
| Lista do backend (chaves, ideias, lacunas) | de6389a | 19 dez |
