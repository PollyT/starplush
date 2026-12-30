#!/usr/bin/env node
/* 星棉猫 Starplush · WorkBuddy 注入器
 * 通过本机回环 CDP 向 WorkBuddy 的 renderer 注入 starplush.css 与粉色小猫浮层。
 * 不修改 app.asar；移除 style 与 #starplush-pet 即恢复原生。
 */
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const STYLE_ID = 'starplush-workbuddy-style';
const PET_ID = 'starplush-pet';

function parseArgs(argv) {
  const out = { port: Number(process.env.STARPLUSH_PORT || 39223), watch: false, remove: false, status: false, exitWhenGone: false, intervalMs: 1200 };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--port' || a === '-p') out.port = Number(argv[++i]);
    else if (a === '--watch' || a === '-w') out.watch = true;
    else if (a === '--remove') out.remove = true;
    else if (a === '--status') out.status = true;
    else if (a === '--exit-when-gone') out.exitWhenGone = true;
    else if (a === '--interval') out.intervalMs = Number(argv[++i]);
    else if (a === '--help' || a === '-h') out.help = true;
    else throw new Error(`未知参数：${a}`);
  }
  if (!Number.isInteger(out.port) || out.port <= 0 || out.port > 65535) throw new Error(`端口无效：${out.port}`);
  return out;
}

function loadCss() {
  const assets = path.join(__dirname, 'assets');
  const dataUri = (name) => `data:image/svg+xml;base64,${fs.readFileSync(path.join(assets, name)).toString('base64')}`;
  const theme = fs.readFileSync(path.join(__dirname, 'starplush.css'), 'utf8');
  const icons = fs.readFileSync(path.join(__dirname, 'icons.css'), 'utf8');
  return `${theme}\n\n/* ----- WorkBuddy 图标 ----- */\n${icons}`
    .replaceAll('__CAT_SPRITE__', dataUri('cat.svg'))
    .replaceAll('__HEART_SPRITE__', dataUri('heart.svg'));
}

async function listPages(port) {
  const res = await fetch(`http://127.0.0.1:${port}/json/list`, { signal: AbortSignal.timeout(2000) });
  const data = await res.json();
  return data.filter((t) => t.type === 'page' && /renderer\/index\.html/.test(t.url) && t.webSocketDebuggerUrl);
}

class Cdp {
  constructor(url) {
    this.url = url;
    this.id = 0;
    this.pending = new Map();
  }
  async open() {
    this.ws = new WebSocket(this.url);
    await new Promise((resolve, reject) => {
      const timer = setTimeout(() => reject(new Error('连接 CDP 超时')), 5000);
      this.ws.onopen = () => { clearTimeout(timer); resolve(); };
      this.ws.onerror = () => { clearTimeout(timer); reject(new Error('CDP WebSocket 连接失败')); };
    });
    this.ws.onmessage = (ev) => {
      const msg = JSON.parse(ev.data);
      if (msg.id && this.pending.has(msg.id)) {
        this.pending.get(msg.id)(msg);
        this.pending.delete(msg.id);
      }
    };
  }
  send(method, params = {}) {
    return new Promise((resolve, reject) => {
      const id = ++this.id;
      const timer = setTimeout(() => { this.pending.delete(id); reject(new Error(`${method} 超时`)); }, 8000);
      this.pending.set(id, (msg) => { clearTimeout(timer); resolve(msg); });
      this.ws.send(JSON.stringify({ id, method, params }));
    });
  }
  async evaluate(expression) {
    const res = await this.send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
    if (res.result?.exceptionDetails) {
      const details = res.result.exceptionDetails;
      throw new Error(details.exception?.description || details.text || '页面脚本异常');
    }
    return res.result?.result?.value;
  }
  close() { try { this.ws?.close(); } catch {} }
}

function injectionExpression(css, hash) {
  return `(() => {
    const id = ${JSON.stringify(STYLE_ID)};
    let style = document.getElementById(id);
    if (!style) {
      style = document.createElement('style');
      style.id = id;
      style.setAttribute('data-starplush', '');
      document.head.appendChild(style);
    }
    if (style.getAttribute('data-starplush-hash') !== ${JSON.stringify(hash)} || style.textContent.length < 100) {
      style.textContent = ${JSON.stringify(css)};
      style.setAttribute('data-starplush-hash', ${JSON.stringify(hash)});
    }
    let pet = document.getElementById(${JSON.stringify(PET_ID)});
    if (!pet) {
      pet = document.createElement('div');
      pet.id = ${JSON.stringify(PET_ID)};
      pet.setAttribute('aria-hidden', 'true');
      pet.innerHTML = '<span class="starplush-pet__bubble"><span class="starplush-pet__text"><span class="starplush-pet__heart"></span><span class="starplush-pet__dot"></span><span class="starplush-pet__dot"></span><span class="starplush-pet__dot"></span></span></span>';
      document.body.appendChild(pet);
    }
    const shell = document.querySelector('.conversation-shell');
    if (shell && pet) {
      if (pet.parentElement !== shell) shell.prepend(pet);
    } else if (pet && pet.parentElement !== document.body) {
      document.body.appendChild(pet);
    }
    document.documentElement.setAttribute('data-starplush', 'applied');
    return { href: location.href, title: document.title, applied: true };
  })()`;
}

const checkExpression = `(() => {
  const style = document.getElementById(${JSON.stringify(STYLE_ID)});
  const pet = document.getElementById(${JSON.stringify(PET_ID)});
  const shell = document.querySelector('.conversation-shell');
  return {
    href: location.href,
    title: document.title,
    style: Boolean(style),
    hash: style?.getAttribute('data-starplush-hash') || null,
    pet: Boolean(pet),
    hasShell: Boolean(shell),
    petInShell: Boolean(shell && pet && pet.parentElement === shell),
    theme: document.documentElement.getAttribute('data-theme'),
    applied: document.documentElement.getAttribute('data-starplush')
  };
})()`;

const removeExpression = `(() => {
  document.getElementById(${JSON.stringify(STYLE_ID)})?.remove();
  document.getElementById(${JSON.stringify(PET_ID)})?.remove();
  document.documentElement.removeAttribute('data-starplush');
  return { href: location.href, title: document.title, removed: true };
})()`;

async function withPages(port, fn) {
  const targets = await listPages(port);
  if (!targets.length) throw new Error(`端口 ${port} 上没有找到 WorkBuddy 页面。请确认已用带调试端口的 WorkBuddy 启动。`);
  const results = [];
  for (const target of targets) {
    const cdp = new Cdp(target.webSocketDebuggerUrl);
    try {
      await cdp.open();
      results.push(await fn(cdp, target));
    } catch (err) {
      results.push({ href: target.url, error: String(err?.message || err) });
    } finally {
      cdp.close();
    }
  }
  return results;
}

function printResults(results, verb) {
  for (const r of results) {
    if (r.error) console.error(`  ✗ ${shortHref(r.href)}\n    ${r.error}`);
    else console.log(`  ✓ ${verb}：${r.title || ''} ${r.theme ? `[${r.theme}]` : ''} ${shortHref(r.href).slice(0, 90)}`);
  }
  if (results.some((r) => r.error)) process.exitCode = 1;
}

const shortHref = (href) => (href || '').split('?')[0];

async function main() {
  const opts = parseArgs(process.argv.slice(2));
  if (opts.help) {
    console.log('用法：node inject.mjs [--port 39223] [--watch] [--exit-when-gone] [--remove] [--status]');
    console.log('  --watch   持续监听，页面刷新 / 应用重启后自动重新注入');
    console.log('  --exit-when-gone  监听模式下，WorkBuddy 退出约 20 秒后自动结束');
    console.log('  --remove  移除样式与小猫，恢复 WorkBuddy 原生外观');
    console.log('  --status  查看当前各窗口是否已注入');
    return;
  }
  const css = loadCss();
  const hash = crypto.createHash('sha1').update(css).digest('hex');

  if (opts.status) {
    const results = await withPages(opts.port, (c) => c.evaluate(checkExpression));
    for (const r of results) {
      if (r.error) console.error(`  ✗ ${shortHref(r.href)}\n    ${r.error}`);
      else {
        const applied = r.style && r.pet && r.applied === 'applied' && (!r.hasShell || r.petInShell);
        console.log(`  ${applied ? '✓ 已注入' : '· 未注入'}：${r.title || ''} [${r.theme || '?'}] ${shortHref(r.href).slice(0, 90)}`);
      }
    }
    if (results.some((r) => r.error)) process.exitCode = 1;
    return;
  }
  if (opts.remove) {
    printResults(await withPages(opts.port, (c) => c.evaluate(removeExpression)), '已移除');
    return;
  }
  if (opts.watch) {
    console.log(`星棉猫 Starplush 正在监听 WorkBuddy（CDP ${opts.port}，Ctrl+C 停止）`);
    const seen = new Map();
    let goneSince = 0;
    for (;;) {
      let targets = [];
      try { targets = await listPages(opts.port); } catch { /* 应用尚未就绪 */ }
      if (targets.length) goneSince = 0;
      else if (opts.exitWhenGone) {
        goneSince = goneSince || Date.now();
        if (Date.now() - goneSince > 20_000) {
          console.log('WorkBuddy 已退出，监听结束。');
          return;
        }
      }
      for (const target of targets) {
        const cdp = new Cdp(target.webSocketDebuggerUrl);
        try {
          await cdp.open();
          const state = await cdp.evaluate(checkExpression);
          const ready = state?.style && state?.pet && state?.hash === hash && state?.applied === 'applied' && (!state?.hasShell || state?.petInShell);
          if (!ready) {
            const res = await cdp.evaluate(injectionExpression(css, hash));
            console.log(`  ↻ 已注入：${res?.title || ''} [${state?.theme || '?'}] ${shortHref(target.url).slice(0, 80)}`);
          } else if (!seen.has(target.id)) {
            console.log(`  ✓ 已就绪：${state.title || ''} [${state.theme || '?'}]`);
          }
          seen.set(target.id, true);
        } catch { /* 页面刷新时连接会断开，下一轮重试 */ }
        finally { cdp.close(); }
      }
      await new Promise((r) => setTimeout(r, opts.intervalMs));
    }
  }
  printResults(await withPages(opts.port, (c) => c.evaluate(injectionExpression(css, hash))), '已注入');
}

main().catch((err) => {
  console.error(`错误：${err?.message || err}`);
  process.exit(1);
});
