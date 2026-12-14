// =====================================================================
// 📖 ENVIO DA ORAÇÃO VIA BAILEYS (WhatsApp, SEM navegador)
// =====================================================================
// Envia um cartão de oração JÁ PRONTO (gerado pelo projeto Python em
// C:\Projetos\Oracao\prontas\oracao_<periodo>.png) para um grupo do WhatsApp,
// usando a biblioteca Baileys. NÃO abre navegador, NÃO usa WhatsApp Web com
// interface — fala o protocolo direto, então roda em segundo plano, mesmo com
// a tela bloqueada, e não sofre com "reloginho"/login do Windows.
//
// PRÉ-REQUISITOS (uma vez):
//   cd C:\Projetos\Oracao_Baileys
//   npm install
//
// LOGIN (uma vez — escaneie o QR com o WhatsApp do celular):
//   node enviar.js --login
//   (a sessão fica salva em ./auth e não pede QR de novo)
//
// ENVIO (nos horários):
//   node enviar.js manha
//   node enviar.js tarde
//   node enviar.js noite
//
// Na 1ª vez, use --descobrir para LISTAR seus grupos e achar o ID exato:
//   node enviar.js --descobrir
// Depois coloque o ID (algo como 123456789-098765@g.us) em GRUPO_ID abaixo,
// OU deixe NOME_GRUPO preenchido para casar pelo nome automaticamente.
// =====================================================================

import {
  makeWASocket,
  useMultiFileAuthState,
  DisconnectReason,
  fetchLatestBaileysVersion,
} from '@whiskeysockets/baileys';
import { Boom } from '@hapi/boom';
import qrcode from 'qrcode-terminal';
import pino from 'pino';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));

// --- CONFIGURAÇÃO ---
const NOME_GRUPO = 'teste orações';        // nome EXATO do grupo (fallback)
const GRUPO_ID = '120363430799574047@g.us'; // ID do grupo "teste orações"
const PASTA_PRONTAS = 'C:\\Projetos\\Oracao\\prontas'; // cartões do Python
const AUTH_DIR = path.join(__dirname, 'auth');
const LOG_FILE = path.join(__dirname, 'oracao_baileys.log');

const LEGENDAS = {
  manha: '🌅 Oração da Manhã — Click To Pray',
  tarde: '☕ Oração da Tarde — Click To Pray',
  noite: '🌙 Oração da Noite — Click To Pray',
};

function log(msg) {
  // Hora LOCAL (não UTC). O 'sv-SE' formata como "AAAA-MM-DD HH:MM:SS",
  // igual ao log do Python, usando o fuso do PC.
  const agora = new Date().toLocaleString('sv-SE');
  const linha = `[${agora}] ${msg}`;
  console.log(linha);
  try { fs.appendFileSync(LOG_FILE, linha + '\n'); } catch {}
}

function caminhoImagem(periodo) {
  return path.join(PASTA_PRONTAS, `oracao_${periodo}.png`);
}

// Abre o socket do WhatsApp, cuidando do QR (1ª vez) e RECONEXÃO automática.
//
// Detalhe importante: logo após escanear o QR, o WhatsApp manda o cliente
// reiniciar a conexão com um "stream error 515" (DisconnectReason.restart...).
// Isso é NORMAL — as credenciais já foram salvas. Precisamos apenas RECONECTAR
// automaticamente (não desistir). O mesmo vale para quedas transitórias.
// Só paramos de vez em caso de logout (sessão revogada no celular).
async function conectar(tentativa = 1) {
  const MAX_TENTATIVAS = 6;
  const { state, saveCreds } = await useMultiFileAuthState(AUTH_DIR);
  const { version } = await fetchLatestBaileysVersion();

  const sock = makeWASocket({
    version,
    auth: state,
    logger: pino({ level: 'silent' }),
    printQRInTerminal: false, // imprimimos o QR nós mesmos (mais legível)
  });

  sock.ev.on('creds.update', saveCreds);

  return new Promise((resolve, reject) => {
    let resolvido = false;
    sock.ev.on('connection.update', (update) => {
      const { connection, lastDisconnect, qr } = update;
      if (qr) {
        log('Escaneie o QR Code abaixo com o WhatsApp do celular:');
        qrcode.generate(qr, { small: true });
      }
      if (connection === 'open') {
        resolvido = true;
        log('Conectado ao WhatsApp.');
        resolve(sock);
      } else if (connection === 'close') {
        if (resolvido) return; // já estávamos conectados; ignora
        const code = new Boom(lastDisconnect?.error)?.output?.statusCode;
        if (code === DisconnectReason.loggedOut) {
          log('Sessão encerrada (logout). Rode com --login e escaneie o QR.');
          reject(new Error('loggedOut'));
          return;
        }
        // 515 (restartRequired) ou queda transitória -> reconecta sozinho
        if (tentativa < MAX_TENTATIVAS) {
          log(`Conexão reiniciando (code=${code}). Reconectando... ` +
            `(tentativa ${tentativa + 1}/${MAX_TENTATIVAS})`);
          setTimeout(() => {
            conectar(tentativa + 1).then(resolve).catch(reject);
          }, 2000);
        } else {
          log(`Conexão caiu (code=${code}) e esgotou as tentativas.`);
          reject(new Error('connectionClosed'));
        }
      }
    });
  });
}

// Encontra o ID do grupo: usa GRUPO_ID se definido, senão casa pelo nome.
async function resolverGrupo(sock) {
  if (GRUPO_ID) return GRUPO_ID;
  const grupos = await sock.groupFetchAllParticipating();
  for (const id of Object.keys(grupos)) {
    if (grupos[id].subject === NOME_GRUPO) return id;
  }
  // tolerante: tenta por "contém" se não achou exato
  for (const id of Object.keys(grupos)) {
    if (grupos[id].subject?.toLowerCase().includes(NOME_GRUPO.toLowerCase())) {
      return id;
    }
  }
  throw new Error(`Grupo "${NOME_GRUPO}" não encontrado. ` +
    `Rode "node enviar.js --descobrir" para listar os grupos e seus IDs.`);
}

async function descobrirGrupos(sock) {
  const grupos = await sock.groupFetchAllParticipating();
  log('=== SEUS GRUPOS (nome | id) ===');
  for (const id of Object.keys(grupos)) {
    log(`${grupos[id].subject}  |  ${id}`);
  }
}

async function enviarPeriodo(sock, periodo) {
  const img = caminhoImagem(periodo);
  if (!fs.existsSync(img)) {
    throw new Error(`Cartão pronto não existe: ${img}. ` +
      `Rode a preparação no Python: enviar_oracao.py --preparar`);
  }
  const grupoId = await resolverGrupo(sock);
  log(`Enviando ${periodo} para o grupo ${grupoId} ...`);
  const buffer = fs.readFileSync(img);
  await sock.sendMessage(grupoId, {
    image: buffer,
    caption: LEGENDAS[periodo] || '',
  });
  log(`Imagem (${periodo}) enviada com sucesso!`);
}

async function main() {
  const args = process.argv.slice(2);
  const soLogin = args.includes('--login');
  const descobrir = args.includes('--descobrir');
  const periodo = args.find((a) => !a.startsWith('-')) || 'manha';

  let sock;
  try {
    sock = await conectar();
  } catch (e) {
    log(`ERRO ao conectar: ${e.message}`);
    process.exit(1);
  }

  try {
    if (soLogin) {
      log('Login concluído. Sessão salva em ./auth. Já pode agendar os envios.');
    } else if (descobrir) {
      await descobrirGrupos(sock);
    } else {
      if (!['manha', 'tarde', 'noite'].includes(periodo)) {
        log(`Período inválido: "${periodo}". Use manha, tarde ou noite.`);
        process.exit(1);
      }
      await enviarPeriodo(sock, periodo);
    }
  } catch (e) {
    log(`ERRO: ${e.message}`);
    process.exitCode = 1;
  } finally {
    // dá um tempo para o envio concluir no servidor e encerra
    await new Promise((r) => setTimeout(r, 4000));
    try { await sock.end(); } catch {}
    process.exit(process.exitCode || 0);
  }
}

main();
