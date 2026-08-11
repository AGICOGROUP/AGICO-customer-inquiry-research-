const { chromium } = require('playwright');
const path = require('path');

const report = path.resolve(__dirname, '..', 'reports', 'F_Kneifel_个人买家_背调报告_v1_20260810.html');
const desktopShot = path.resolve(__dirname, '..', 'reports', 'F_Kneifel_summary_preview.png');
const mobileShot = path.resolve(__dirname, '..', 'reports', 'F_Kneifel_summary_mobile_preview.png');

(async () => {
  const browser = await chromium.launch({
    headless: true,
    executablePath: 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
  });
  const page = await browser.newPage({ viewport: { width: 1180, height: 900 }, deviceScaleFactor: 1 });
  await page.goto(`file:///${report.replace(/\\/g, '/')}`);

  const desktop = await page.evaluate(() => {
    const grid = document.querySelector('.key-summary-grid');
    const risk = document.querySelector('.risk-status-text');
    const gauge = document.querySelector('.value-score-gauge');
    const style = getComputedStyle(risk);
    return {
      cards: document.querySelectorAll('[data-summary-item]').length,
      columns: getComputedStyle(grid).gridTemplateColumns.split(' ').length,
      riskBackground: style.backgroundColor,
      riskBorder: style.borderStyle,
      riskShadow: style.boxShadow,
      gaugeWidth: Math.round(gauge.getBoundingClientRect().width),
      overflow: document.documentElement.scrollWidth - innerWidth,
    };
  });

  await page.setViewportSize({ width: 390, height: 844 });
  await page.reload();
  const mobile = await page.evaluate(() => ({
    columns: getComputedStyle(document.querySelector('.key-summary-grid')).gridTemplateColumns.split(' ').length,
    overflow: document.documentElement.scrollWidth - innerWidth,
    widest: [...document.querySelectorAll('body *')]
      .map(element => ({ tag: element.tagName, cls: element.className || '', width: element.scrollWidth, right: element.getBoundingClientRect().right }))
      .filter(item => item.width > innerWidth || item.right > innerWidth + 1)
      .sort((a, b) => b.right - a.right)
      .slice(0, 8),
  }));

  if (desktop.cards !== 6 || desktop.columns !== 3) throw new Error(`desktop summary mismatch: ${JSON.stringify(desktop)}`);
  if (desktop.riskBackground !== 'rgba(0, 0, 0, 0)' || desktop.riskBorder !== 'none' || desktop.riskShadow !== 'none') {
    throw new Error(`risk text has container styling: ${JSON.stringify(desktop)}`);
  }
  if (desktop.gaugeWidth !== 150 || desktop.overflow > 0) throw new Error(`desktop layout mismatch: ${JSON.stringify(desktop)}`);
  if (mobile.columns !== 1 || mobile.overflow > 0) throw new Error(`mobile layout mismatch: ${JSON.stringify(mobile)}`);
  await page.setViewportSize({ width: 1180, height: 900 });
  await page.reload();
  await page.screenshot({ path: desktopShot, clip: { x: 0, y: 0, width: 1180, height: 900 }, timeout: 10000 });
  await page.setViewportSize({ width: 390, height: 844 });
  await page.reload();
  await page.screenshot({ path: mobileShot, clip: { x: 0, y: 0, width: 390, height: 844 }, timeout: 10000 });
  console.log(JSON.stringify({ desktop, mobile }));
  await browser.close();
})().catch(error => {
  console.error(error);
  process.exit(1);
});
