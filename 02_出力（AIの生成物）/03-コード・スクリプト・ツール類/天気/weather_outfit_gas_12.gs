// ============================================================
// 今日の服装アドバイス - 毎朝7時自動メール送信
// Google Apps Script (GAS)
// ============================================================

// ★ここだけ設定してください★
const GEMINI_API_KEY = 'YOUR_GEMINI_API_KEY'; // Gemini APIキーを貼り付け
const CITY           = '和光市';
const LAT            = 35.781;
const LON            = 139.606;
const ELEVATION      = 41;      // 和光市役所付近の海抜（m）。気温の標高補正に使用。
const WEATHER_MODEL  = 'jma_msm'; // 直近数日の日本向け精度を優先。失敗時はBest Matchへフォールバック。
const CELL_SELECTION = 'nearest'; // 指定座標に最も近いグリッドを使う。

// ------------------------------------------------------------
// メイン関数（トリガーで毎朝7時に実行）
// ------------------------------------------------------------
function sendDailyOutfitMail() {
  try {
    // 1. 天気データ取得
    const weather = fetchWeather();

    // 2. 服装アドバイス生成
    const advice = generateAdvice(weather);

    // 3. メール送信
    sendMail(weather, advice);

    Logger.log('送信完了');
  } catch (e) {
    Logger.log('エラー: ' + e.message);
    // ウェブアプリのURLを取得
    const webAppUrl = ScriptApp.getService().getUrl();
    const errHtml = `
<div style="font-family:sans-serif;max-width:480px;margin:0 auto;background:#f0f7f2;border-radius:20px;overflow:hidden;border:1.5px solid #c8dfd0;">
  <div style="background:#2d7a4f;padding:22px 24px 18px;">
    <div style="color:#fff;font-size:20px;font-weight:900;">今日の服装</div>
    <div style="color:#a8d8b8;font-size:12px;margin-top:5px;">${Utilities.formatDate(new Date(), 'Asia/Tokyo', 'M月d日（E）')} · ${CITY}</div>
  </div>
  <div style="padding:24px;">
    <div style="background:#fff8f0;border:1.5px solid #e8c898;border-radius:12px;padding:16px;margin-bottom:20px;color:#c06020;">
      <div style="font-weight:700;font-size:14px;margin-bottom:8px;">▲ データ取得エラー</div>
      <div style="font-size:13px;line-height:1.7;">${e.message}</div>
    </div>
    <div style="text-align:center;">
      <a href="${webAppUrl}" style="display:inline-block;background:#2d7a4f;color:#fff;font-size:14px;font-weight:700;padding:14px 32px;border-radius:12px;text-decoration:none;">ブラウザで確認する</a>
      <div style="margin-top:10px;font-size:11px;color:#7a9e8a;">上のボタンからリアルタイムで今日の服装を確認できます</div>
    </div>
  </div>
</div>`;
    GmailApp.sendEmail(
      Session.getActiveUser().getEmail(),
      '⚠️ ' + Utilities.formatDate(new Date(), 'Asia/Tokyo', 'M月d日（E）') + 'の天気レポート【エラー】',
      'エラー: ' + e.message + '\n\nブラウザで確認: ' + webAppUrl,
      { htmlBody: errHtml }
    );
  }
}

// ------------------------------------------------------------
// Open-Meteo から気温・降水量・天気コードを取得
// ------------------------------------------------------------
function buildWeatherUrl(endpoint, model, startDate, endDate) {
  const modelParam = model ? `&models=${encodeURIComponent(model)}` : '';
  return `https://api.open-meteo.com/v1/${endpoint}?latitude=${LAT}&longitude=${LON}&elevation=${ELEVATION}&hourly=temperature_2m,precipitation,weathercode&daily=temperature_2m_min,temperature_2m_max&timezone=Asia%2FTokyo${modelParam}&cell_selection=${CELL_SELECTION}&start_date=${startDate}&end_date=${endDate}`;
}

function fetchWeatherData(today, dayAfter) {
  const candidates = [
    { endpoint: 'jma', model: WEATHER_MODEL, label: 'JMA MSM' },
    { endpoint: 'forecast', model: '', label: 'Best Match' },
  ];

  let lastError = '';
  for (const candidate of candidates) {
    const url = buildWeatherUrl(candidate.endpoint, candidate.model, today, dayAfter);
    const res = UrlFetchApp.fetch(url, { muteHttpExceptions: true });
    const code = res.getResponseCode();
    if (code === 200) {
      Logger.log('天気モデル: ' + candidate.label + ' / cell=' + CELL_SELECTION + ' / elevation=' + ELEVATION + 'm');
      return { data: JSON.parse(res.getContentText()), modelLabel: candidate.label };
    }
    lastError = `${candidate.label}: HTTP ${code}`;
    Logger.log('天気データ取得失敗: ' + lastError);
  }

  throw new Error('天気データ取得失敗 (' + lastError + ')');
}

function fetchWeather() {
  const today = Utilities.formatDate(new Date(), 'Asia/Tokyo', 'yyyy-MM-dd');

  // 同じ日にすでに取得済みならキャッシュを返す（API上限対策）
  const props     = PropertiesService.getScriptProperties();
  const cacheKey  = `weather_cache_${today}_${WEATHER_MODEL}_${CELL_SELECTION}_${ELEVATION}`;
  const cached    = props.getProperty(cacheKey);
  if (cached) {
    Logger.log('キャッシュから取得');
    return JSON.parse(cached);
  }
  const d1 = new Date(); d1.setDate(d1.getDate() + 1);
  const d2 = new Date(); d2.setDate(d2.getDate() + 2);
  const tomorrow = Utilities.formatDate(d1, 'Asia/Tokyo', 'yyyy-MM-dd');
  const dayAfter = Utilities.formatDate(d2, 'Asia/Tokyo', 'yyyy-MM-dd');

  let forecast;
  try {
    forecast = fetchWeatherData(today, dayAfter);
  } catch (e) {
    // 昨日のキャッシュがあれば代用（前日データで近似）
    const allKeys = PropertiesService.getScriptProperties().getProperties();
    const lastKey = Object.keys(allKeys).filter(k => k.startsWith('weather_cache_')).sort().pop();
    if (lastKey) {
      Logger.log('天気APIエラー: 前回キャッシュで代用 (' + lastKey + ')');
      const old = JSON.parse(allKeys[lastKey]);
      old._fromCache = true;
      return old;
    }
    throw e;
  }

  const data         = forecast.data;
  const hours        = data.hourly.time;
  const temps        = data.hourly.temperature_2m;
  const precips      = data.hourly.precipitation;
  const weatherCodes = data.hourly.weathercode;
  const dailyDates   = data.daily.time;
  const dailyMins    = data.daily.temperature_2m_min;
  const dailyMaxs    = data.daily.temperature_2m_max;

  // 指定日・時刻の気温を取得
  const getTemp = (date, h) => {
    const idx = hours.indexOf(`${date}T${String(h).padStart(2,'0')}:00`);
    return idx >= 0 ? Math.round(temps[idx]) : null;
  };

  const getDailyTemps = (date) => {
    const idx = dailyDates.indexOf(date);
    if (idx >= 0 && dailyMins[idx] != null && dailyMaxs[idx] != null) {
      return {
        min: Math.round(dailyMins[idx]),
        max: Math.round(dailyMaxs[idx]),
      };
    }
    const dayTemps = hours
      .map((time, i) => time.startsWith(date + 'T') ? temps[i] : null)
      .filter(t => t != null);
    return {
      min: dayTemps.length ? Math.round(Math.min(...dayTemps)) : null,
      max: dayTemps.length ? Math.round(Math.max(...dayTemps)) : null,
    };
  };

  // 指定日の3時間ごとタイムライン
  const getTimeline = (date) => {
    return [6, 9, 12, 15, 18, 21].map(h => {
      const idx   = hours.indexOf(`${date}T${String(h).padStart(2,'0')}:00`);
      const wcode = idx >= 0 ? weatherCodes[idx] : 0;
      const prec  = idx >= 0 ? (precips[idx] || 0) : 0;
      return { h, label: wmoIcon(wcode, h >= 6 && h <= 18), prec };
    });
  };

  // 指定日の傘判定
  const getUmbrella = (date) => {
    let total = 0;
    for (let h = 0; h < 24; h++) {
      const idx = hours.indexOf(`${date}T${String(h).padStart(2,'0')}:00`);
      if (idx >= 0) total += precips[idx] || 0;
    }
    return total < 0.5 ? '傘不要' : total < 5 ? '折り畳み傘を' : '傘必須';
  };

  // 当日
  const morning      = getTemp(today, 7);
  const noon         = getTemp(today, 13);
  const night        = getTemp(today, 20);
  const rainText     = getRainTimingForDate(hours, precips, today);
  const month        = new Date().getMonth() + 1;
  const pollenText   = getPollenLevel(month);
  const totalPrecip  = precips.slice(0, 24).reduce((a, b) => a + (b || 0), 0);
  const umbrella     = totalPrecip < 0.5 ? '傘不要' : totalPrecip < 5 ? '折り畳み傘を' : '傘必須';
  const timelineData = getTimeline(today);
  const { min: minTemp, max: maxTemp } = getDailyTemps(today);

  // 翌日
  const tom = {
    m:        getTemp(tomorrow, 7),
    n:        getTemp(tomorrow, 13),
    ni:       getTemp(tomorrow, 20),
    ...getDailyTemps(tomorrow),
    rain:     getRainTimingForDate(hours, precips, tomorrow),
    umbrella: getUmbrella(tomorrow),
    timeline: getTimeline(tomorrow),
  };

  // 翌々日
  const da = {
    m:        getTemp(dayAfter, 7),
    n:        getTemp(dayAfter, 13),
    ni:       getTemp(dayAfter, 20),
    ...getDailyTemps(dayAfter),
    rain:     getRainTimingForDate(hours, precips, dayAfter),
    umbrella: getUmbrella(dayAfter),
    timeline: getTimeline(dayAfter),
  };

  const result = {
    morning, noon, night, minTemp, maxTemp, rainText, pollenText, umbrella,
    timelineData, today, tomorrow, dayAfter, tom, da,
    weatherModel: forecast.modelLabel,
    cellSelection: CELL_SELECTION,
    elevation: ELEVATION,
  };

  // 結果をキャッシュに保存（当日のみ有効）
  props.setProperty(cacheKey, JSON.stringify(result));
  Logger.log('APIから取得してキャッシュ保存');

  return result;
}

function getRainTiming(hours, precips, today) {
  return getRainTimingForDate(hours, precips, today);
}

function getRainTimingForDate(hours, precips, date) {
  const slots = [
    { label: '朝',   range: [6, 9]   },
    { label: '昼',   range: [11, 14] },
    { label: '夕方', range: [16, 19] },
    { label: '夜',   range: [20, 23] },
  ];
  const rainy = [];
  slots.forEach(slot => {
    let sum = 0;
    for (let h = slot.range[0]; h <= slot.range[1]; h++) {
      const idx = hours.indexOf(`${date}T${String(h).padStart(2,'0')}:00`);
      if (idx >= 0) sum += precips[idx] || 0;
    }
    if (sum >= 0.5) rainy.push(slot.label);
  });
  if (rainy.length === 0)  return 'なし';
  if (rainy.length >= 4)   return '1日中';
  return rainy.join('・') + 'から';
}

// ------------------------------------------------------------
// 花粉レベル（月別）
// ------------------------------------------------------------
function getPollenLevel(month) {
  if (month === 2)              return 'やや多め';
  if (month === 3)              return '非常に多い';
  if (month === 4)              return '多め';
  if (month === 5)              return 'やや多め';
  if (month >= 6 && month <= 8) return '少なめ';
  if (month === 9 || month === 10) return 'やや多め（ブタクサ）';
  return '少なめ';
}

// ------------------------------------------------------------
// WMOコード → 天気アイコン
// ------------------------------------------------------------
function wmoIcon(code, isDay) {
  if (code === 0)         return isDay ? '快晴' : '晴夜';
  if (code <= 2)          return isDay ? '晴れ' : '薄曇';
  if (code === 3)         return '曇り';
  if (code <= 49)         return '霧';
  if (code <= 67)         return '雨';
  if (code <= 77)         return '雪';
  if (code <= 82)         return '小雨';
  if (code <= 86)         return '小雪';
  if (code <= 99)         return '雷雨';
  return '不明';
}

// ------------------------------------------------------------
// 天気の性格（アラート文）
// ------------------------------------------------------------
function getAlert(m, n, ni) {
  const diff = n - m;
  if (n <= 9)  return m <= 3 ? '外でスマホ触ろうとしたら手がかじかんで無理ぐらいめっちゃ寒い日' : '真冬が再び襲来な日';
  if (n <= 14) return diff >= 7 ? '朝は冬の寒さで昼以降は和らぐ日' : '朝晩寒く昼も少し肌寒い日';
  if (n <= 19) {
    if (m <= 7)    return '朝だけ冬で昼以降は春っぽい日';
    if (diff >= 7) return '朝晩寒く昼は寒さ和らぐ日';
    return '朝晩肌寒く昼は少し和らぐ日';
  }
  if (n <= 24) {
    if (m <= 9)    return '朝冬で昼春で夜秋の日';
    if (diff >= 8) return '朝晩肌寒く昼は春の暖かさの日';
    return '朝晩は寒く昼は春になる日';
  }
  return m <= 17 ? '朝だけ肌寒く昼以降は過ごしやすい日' : '朝晩涼しく昼は過ごしやすい日';
}

// ------------------------------------------------------------
// 気温帯別服装ルール
// ------------------------------------------------------------
function getOutfitRule(m, n) {
  const diff = n - m;
  if (n <= 9)  return '真冬装備。インナー：スウェット／パーカー＋カーディガン、またはヒートテック＋ニット。アウター：ダウン／MA-1／チェスターコート。手袋推奨。薄着厳禁。';
  if (n <= 14) return diff >= 7
    ? '朝晩は冬アウター（MA-1／チェスターコート）、昼以降はトレンチ／レザーに切り替え可。インナー：スウェット／パーカー／長袖シャツ＋カーディガン。'
    : 'インナー：スウェット／パーカー／シャツ＋カーディガン。アウター：MA-1／キルティング／マウンテンパーカーなど冬アウター。';
  if (n <= 19) return diff >= 7
    ? '朝はMA-1／チェスターコートなど、昼以降はトレンチ／レザーに。インナー：パーカー／スウェット／長袖シャツ＋薄手カーディガン（暑がりはロンTのみ）。'
    : 'インナー：スウェット／パーカー／長袖シャツ＋カーディガン（暑がりはロンTのみ）。アウター：トレンチ／レザー／ナイロンパーカー。';
  if (n <= 24) return '春アウター。インナー：長袖シャツ／ロンT（朝晩だけカーディガン／ベスト追加）。アウター：トレンチ／コーチジャケット／レザー。昼間はアウター不要。';
  return '初夏。半袖（寒がりは長袖シャツ）。薄手カーディガン／ジャケット程度。暑がりは半袖のみでOK。脱ぎ着しやすい服装を。';
}

function getOutfitTweet(m, n) {
  const diff = n - m;
  if (n <= 9) {
    return '服はスウェット＋カーディガン／ヒートテック＋ニットにダウン／MA-1／チェスターコートでOKです。';
  }
  if (n <= 14) {
    if (diff >= 7) {
      return '服は［朝］スウェット／パーカー＋冬アウター ［昼以降］長袖シャツ＋トレンチ／レザーでOKです。';
    }
    return '服はスウェット／パーカー＋カーディガンにMA-1／キルティング／マウンテンパーカーでOKです。';
  }
  if (n <= 19) {
    if (diff >= 7) {
      return '服は［朝］パーカー／スウェット＋MA-1 ［昼以降］ロンT／長袖シャツ＋トレンチ／レザーでOKです。';
    }
    return '服はロンT／長袖シャツ＋カーディガンにトレンチ／レザー／ナイロンパーカーでOKです。';
  }
  if (n <= 24) {
    if (diff >= 7) {
      return '服は［朝］長袖シャツ＋カーディガン ［昼以降］ロンT／長袖シャツのみでOKです。';
    }
    return '服は長袖シャツ／ロンTに朝晩だけカーディガン、昼はアウターなしでOKです。';
  }
  return '服は半袖に薄手カーディガン／ジャケットでOKです。暑がりは半袖のみでOKです。';
}

function getPollenJoke(pollenText) {
  if (pollenText.indexOf('非常に多い') >= 0) return '鼻もげる花粉量です。';
  if (pollenText.indexOf('多め') >= 0) return 'うんざりの花粉量です。';
  if (pollenText.indexOf('やや多め') >= 0) return '地味に鼻を削ってくる花粉量です。';
  return '花粉はひとまずおとなしいです。';
}

function buildFallbackAdvice(weather) {
  const { morning: m, night: ni, minTemp, maxTemp, rainText, pollenText } = weather;
  const alert = getAlert(minTemp, maxTemp, ni);
  const outfit = getOutfitTweet(minTemp, maxTemp);
  const pollen = getPollenJoke(pollenText);
  const rain = rainText !== 'なし' ? '折りたたみ傘を。' : '外出日和です。';
  return `【まだ家を出てない人へ】今日は今${m}℃、最低${minTemp}℃最高${maxTemp}℃と「${alert}」です。${outfit}${pollen}${rain}僕を信じてください。`;
}

// ------------------------------------------------------------
// Gemini API で服装アドバイス生成
// ------------------------------------------------------------
function generateAdvice(weather) {
  const { morning: m, noon: n, night: ni, minTemp, maxTemp, rainText, pollenText } = weather;
  const alert = getAlert(minTemp, maxTemp, ni);
  const rule  = getOutfitRule(minTemp, maxTemp);

  const prompt = `あなたはお笑い芸人「コットン西村」として、毎朝Xに服装アドバイスを投稿しています。
以下のルールと気象データをもとに、西村さんのスタイルでアドバイスを1件生成してください。

【気象データ】
都市: ${CITY}
現在目安: ${m}℃ / 最低: ${minTemp}℃ / 最高: ${maxTemp}℃ / 13時目安: ${n}℃ / 夜: ${ni}℃
天気の性格: 「${alert}」
花粉: ${pollenText} / 雨: ${rainText}

【気温帯別 服装ルール】
${rule}

【文体ルール（実ツイートから抽出）】
1. 必ず「【まだ家を出てない人へ】」で始める
2. 「今日は今${m}℃、最低${minTemp}℃最高${maxTemp}℃と「${alert}」です。」の形式で書く
3. 「服は〜／〜＋〜でOKです。」とスラッシュ区切りで服を列挙
4. 最低・最高の気温差が7℃以上なら「［朝晩］〜　［昼以降］〜」と時間帯別に書く
5. 花粉情報はユーモラスに（例：「鼻もげる花粉量」「金たわしで鼻洗いたい花粉量」）
6. 雨がある場合は「折りたたみ傘を」と添える
7. 天気がよければ「洗濯日和」「外出日和」などを添える
8. 必ず「僕を信じてください。」で締める
9. 全体150〜220字。改行最小限。

アドバイス本文のみ出力してください。`;

  const url     = `https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key=${GEMINI_API_KEY}`;
  const payload = JSON.stringify({ contents: [{ parts: [{ text: prompt }] }] });
  const options = { method: 'post', contentType: 'application/json', payload, muteHttpExceptions: true };

  let lastError = '';
  for (let attempt = 1; attempt <= 3; attempt++) {
    const res = UrlFetchApp.fetch(url, options);
    const code = res.getResponseCode();
    const body = res.getContentText();
    let data = {};
    try {
      data = body ? JSON.parse(body) : {};
    } catch (e) {
      data = {};
    }

    if (code === 200 && !data.error) {
      return data.candidates[0].content.parts[0].text.trim();
    }

    lastError = data && data.error && data.error.message
      ? data.error.message
      : `HTTP ${code}`;

    if (attempt < 3 && (code === 429 || code === 503 || code >= 500)) {
      Utilities.sleep(1500 * attempt);
      continue;
    }

    break;
  }

  Logger.log('Geminiフォールバック使用: ' + lastError);
  return buildFallbackAdvice(weather);
}

// ------------------------------------------------------------
// メール送信（HTML形式）
// ------------------------------------------------------------
function sendMail(weather, advice) {
  const { morning: m, noon: n, night: ni, minTemp, maxTemp, rainText, pollenText, umbrella, timelineData, today } = weather;
  const alert    = getAlert(minTemp, maxTemp, ni);
  const dateStr  = Utilities.formatDate(new Date(), 'Asia/Tokyo', 'M月d日（E）');
  const subject  = `☀️ ${dateStr}の天気レポート【${CITY}】`;

  const htmlBody = `
<meta name="color-scheme" content="light">
<meta name="supported-color-schemes" content="light">
<style>
  :root { color-scheme: light only; }
  * { color-scheme: light only !important; }
  body { background-color: #f0f7f2 !important; }
</style>
<div style="font-family:'Hiragino Kaku Gothic Pro','Noto Sans JP',sans-serif;max-width:480px;margin:0 auto;background:#f0f7f2 !important;border-radius:20px;overflow:hidden;border:1.5px solid #c8dfd0;color:#1a3028 !important;">

  <!-- ヘッダー -->
  <div style="background:#2d7a4f;padding:22px 24px 18px;">
    <div style="color:#ffffff;font-size:22px;font-weight:900;letter-spacing:-0.01em;">今日の服装</div>
    <div style="color:#a8d8b8;font-size:12px;margin-top:5px;">${dateStr} · ${CITY}</div>
  </div>

  <div style="padding:20px 20px 24px;background:#f0f7f2 !important;">

    <!-- 最低・最高気温 -->
    <table style="width:100%;border-collapse:separate;border-spacing:6px;margin-bottom:14px;">
      <tr>
        <td style="width:50%;text-align:center;padding:12px 6px;background:#ffffff;border-radius:12px;border-top:3px solid #3a7abf;box-shadow:0 2px 8px rgba(45,122,79,0.08);">
          <div style="color:#3a7abf;font-size:10px;letter-spacing:0.08em;margin-bottom:4px;">最低気温</div>
          <div style="font-size:28px;font-weight:700;color:#1a3028 !important;">${minTemp}℃</div>
        </td>
        <td style="width:50%;text-align:center;padding:12px 6px;background:#ffffff;border-radius:12px;border-top:3px solid #c89020;box-shadow:0 2px 8px rgba(45,122,79,0.08);">
          <div style="color:#c89020;font-size:10px;letter-spacing:0.08em;margin-bottom:4px;">最高気温</div>
          <div style="font-size:28px;font-weight:700;color:#1a3028 !important;">${maxTemp}℃</div>
        </td>
      </tr>
    </table>

    <!-- アラート -->
    <div style="background:#fff8f0 !important;border:1.5px solid #e8c898;border-radius:10px;padding:11px 16px;margin-bottom:14px;color:#c06020;font-weight:700;font-size:13px;">
      ▲ ${alert}
    </div>

    <!-- TODAY'S WEATHER -->
    <div style="background:#ffffff !important;border:1.5px solid #c8dfd0;border-radius:14px;padding:16px;margin-bottom:14px;box-shadow:0 2px 8px rgba(45,122,79,0.06);">
      <div style="font-size:9px;color:#7a9e8a;letter-spacing:0.14em;text-transform:uppercase;margin-bottom:12px;">Today's Weather</div>
      <table style="width:100%;border-collapse:collapse;text-align:center;">
        <tr style="border-bottom:1px solid #e4f0e8;">
          ${timelineData.map(d => `<td style="font-size:9px;color:#7a9e8a;padding-bottom:6px;letter-spacing:0.04em;">${d.h}時</td>`).join('')}
        </tr>
        <tr style="border-bottom:1px solid #e4f0e8;">
          ${timelineData.map(d => `<td style="font-size:11px;font-weight:700;color:#1a3028;padding:6px 0;">${d.label}</td>`).join('')}
        </tr>
        <tr>
          ${timelineData.map(d => `<td style="font-size:9px;color:${d.prec > 0 ? '#3a7abf' : '#b0d0bc'};padding-top:6px;">${d.prec > 0 ? d.prec.toFixed(1)+'mm' : '-'}</td>`).join('')}
        </tr>
      </table>
      <div style="margin-top:12px;">
        <span style="font-size:12px;font-weight:700;color:#2d7a4f;background:#d0ead9 !important;padding:4px 14px;border-radius:20px;">${umbrella}</span>
      </div>
    </div>

    <!-- 花粉・雨 -->
    <table style="width:100%;border-collapse:separate;border-spacing:6px;margin-bottom:14px;">
      <tr>
        <td style="background:#ffffff;border:1.5px solid #c8dfd0;border-radius:12px;padding:14px 16px;box-shadow:0 2px 8px rgba(45,122,79,0.06);">
          <div style="font-size:9px;color:#7a9e8a;letter-spacing:0.1em;margin-bottom:5px;">花粉</div>
          <div style="font-size:14px;font-weight:700;color:#3a5a48;">${pollenText}</div>
        </td>
        <td style="background:#ffffff;border:1.5px solid #c8dfd0;border-radius:12px;padding:14px 16px;box-shadow:0 2px 8px rgba(45,122,79,0.06);">
          <div style="font-size:9px;color:#7a9e8a;letter-spacing:0.1em;margin-bottom:5px;">雨</div>
          <div style="font-size:14px;font-weight:700;color:#3a5a48;">${rainText}</div>
        </td>
      </tr>
    </table>

    <!-- 西村スタイル -->
    <div style="background:#ffffff !important;border:1.5px solid #c8dfd0;border-left:4px solid #2d7a4f;border-radius:14px;padding:18px 18px;margin-bottom:20px;box-shadow:0 2px 8px rgba(45,122,79,0.06);">
      <div style="font-size:9px;color:#2d7a4f;letter-spacing:0.14em;text-transform:uppercase;margin-bottom:12px;">● 西村スタイル</div>
      <div style="font-size:14px;line-height:2.0;color:#1a3028;white-space:pre-wrap;">${advice}</div>
    </div>

    <!-- 明日の予報 -->
    <div style="background:#ffffff !important;border:1.5px solid #c8dfd0;border-radius:14px;padding:16px;margin-bottom:12px;box-shadow:0 2px 8px rgba(45,122,79,0.06);">
      <div style="font-size:9px;color:#7a9e8a;letter-spacing:0.14em;text-transform:uppercase;margin-bottom:12px;">Tomorrow</div>
      <table style="width:100%;border-collapse:separate;border-spacing:4px;margin-bottom:12px;">
        <tr>
          <td style="width:50%;text-align:center;padding:8px 4px;background:#f5faf6 !important;border-radius:8px;border-top:2px solid #3a7abf;">
            <div style="color:#3a7abf;font-size:9px;margin-bottom:2px;">最低気温</div>
            <div style="font-size:20px;font-weight:700;color:#1a3028;">${weather.tom.min}℃</div>
          </td>
          <td style="width:50%;text-align:center;padding:8px 4px;background:#f5faf6 !important;border-radius:8px;border-top:2px solid #c89020;">
            <div style="color:#c89020;font-size:9px;margin-bottom:2px;">最高気温</div>
            <div style="font-size:20px;font-weight:700;color:#1a3028;">${weather.tom.max}℃</div>
          </td>
        </tr>
      </table>
      <table style="width:100%;border-collapse:collapse;text-align:center;margin-bottom:10px;">
        <tr>${weather.tom.timeline.map(d => `<td style="font-size:9px;color:#7a9e8a;padding-bottom:4px;">${d.h}時</td>`).join('')}</tr>
        <tr>${weather.tom.timeline.map(d => `<td style="font-size:11px;font-weight:700;color:#1a3028;padding:4px 0;">${d.label}</td>`).join('')}</tr>
        <tr>${weather.tom.timeline.map(d => `<td style="font-size:9px;color:${d.prec > 0 ? '#3a7abf' : '#b0d0bc'};padding-top:4px;">${d.prec > 0 ? d.prec.toFixed(1)+'mm' : '-'}</td>`).join('')}</tr>
      </table>
      <span style="font-size:11px;font-weight:700;color:#2d7a4f;background:#d0ead9 !important;padding:3px 12px;border-radius:20px;">${weather.tom.umbrella}</span>
      <span style="margin-left:8px;font-size:11px;color:#3a5a48;">雨：${weather.tom.rain}</span>
    </div>

    <!-- 明後日の予報 -->
    <div style="background:#ffffff !important;border:1.5px solid #c8dfd0;border-radius:14px;padding:16px;box-shadow:0 2px 8px rgba(45,122,79,0.06);">
      <div style="font-size:9px;color:#7a9e8a;letter-spacing:0.14em;text-transform:uppercase;margin-bottom:12px;">Day After Tomorrow</div>
      <table style="width:100%;border-collapse:separate;border-spacing:4px;margin-bottom:12px;">
        <tr>
          <td style="width:50%;text-align:center;padding:8px 4px;background:#f5faf6 !important;border-radius:8px;border-top:2px solid #3a7abf;">
            <div style="color:#3a7abf;font-size:9px;margin-bottom:2px;">最低気温</div>
            <div style="font-size:20px;font-weight:700;color:#1a3028;">${weather.da.min}℃</div>
          </td>
          <td style="width:50%;text-align:center;padding:8px 4px;background:#f5faf6 !important;border-radius:8px;border-top:2px solid #c89020;">
            <div style="color:#c89020;font-size:9px;margin-bottom:2px;">最高気温</div>
            <div style="font-size:20px;font-weight:700;color:#1a3028;">${weather.da.max}℃</div>
          </td>
        </tr>
      </table>
      <table style="width:100%;border-collapse:collapse;text-align:center;margin-bottom:10px;">
        <tr>${weather.da.timeline.map(d => `<td style="font-size:9px;color:#7a9e8a;padding-bottom:4px;">${d.h}時</td>`).join('')}</tr>
        <tr>${weather.da.timeline.map(d => `<td style="font-size:11px;font-weight:700;color:#1a3028;padding:4px 0;">${d.label}</td>`).join('')}</tr>
        <tr>${weather.da.timeline.map(d => `<td style="font-size:9px;color:${d.prec > 0 ? '#3a7abf' : '#b0d0bc'};padding-top:4px;">${d.prec > 0 ? d.prec.toFixed(1)+'mm' : '-'}</td>`).join('')}</tr>
      </table>
      <span style="font-size:11px;font-weight:700;color:#2d7a4f;background:#d0ead9 !important;padding:3px 12px;border-radius:20px;">${weather.da.umbrella}</span>
      <span style="margin-left:8px;font-size:11px;color:#3a5a48;">雨：${weather.da.rain}</span>
    </div>

  </div>
</div>`;

  GmailApp.sendEmail(
    Session.getActiveUser().getEmail(),
    subject,
    advice, // テキスト版（フォールバック）
    { htmlBody }
  );
}

// ------------------------------------------------------------
// ウェブアプリ用 doGet（エラー時のフォールバックページ）
// ------------------------------------------------------------
function doGet() {
  try {
    const weather = fetchWeather();
    const advice  = generateAdvice(weather);
    const { morning: m, noon: n, night: ni, minTemp, maxTemp, rainText, pollenText, umbrella, timelineData } = weather;
    const alert   = getAlert(minTemp, maxTemp, ni);
    const dateStr = Utilities.formatDate(new Date(), 'Asia/Tokyo', 'M月d日（E）');

    // 予報セクションHTML生成関数
    const forecastSection = (label, data) => `
    <div style="background:#ffffff;border:1.5px solid #c8dfd0;border-radius:14px;padding:16px;margin-bottom:12px;box-shadow:0 2px 8px rgba(45,122,79,0.06);">
      <div style="font-size:9px;color:#7a9e8a;letter-spacing:0.14em;text-transform:uppercase;margin-bottom:12px;">${label}</div>
      <table style="width:100%;border-collapse:separate;border-spacing:4px;margin-bottom:12px;">
        <tr>
          <td style="width:50%;text-align:center;padding:8px 4px;background:#f5faf6;border-radius:8px;border-top:2px solid #3a7abf;">
            <div style="color:#3a7abf;font-size:9px;margin-bottom:2px;">最低気温</div>
            <div style="font-size:20px;font-weight:700;color:#1a3028;">${data.min}℃</div>
          </td>
          <td style="width:50%;text-align:center;padding:8px 4px;background:#f5faf6;border-radius:8px;border-top:2px solid #c89020;">
            <div style="color:#c89020;font-size:9px;margin-bottom:2px;">最高気温</div>
            <div style="font-size:20px;font-weight:700;color:#1a3028;">${data.max}℃</div>
          </td>
        </tr>
      </table>
      <table style="width:100%;border-collapse:collapse;text-align:center;margin-bottom:10px;">
        <tr>${data.timeline.map(d => `<td style="font-size:9px;color:#7a9e8a;padding-bottom:4px;">${d.h}時</td>`).join('')}</tr>
        <tr>${data.timeline.map(d => `<td style="font-size:11px;font-weight:700;color:#1a3028;padding:4px 0;">${d.label}</td>`).join('')}</tr>
        <tr>${data.timeline.map(d => `<td style="font-size:9px;color:${d.prec>0?'#3a7abf':'#b0d0bc'};padding-top:4px;">${d.prec>0?d.prec.toFixed(1)+'mm':'-'}</td>`).join('')}</tr>
      </table>
      <span style="font-size:11px;font-weight:700;color:#2d7a4f;background:#d0ead9;padding:3px 12px;border-radius:20px;">${data.umbrella}</span>
      <span style="margin-left:8px;font-size:11px;color:#3a5a48;">雨：${data.rain}</span>
    </div>`;

    const pageHtml = `<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>今日の服装 - ${dateStr}</title>
</head>
<body style="font-family:'Hiragino Kaku Gothic Pro','Noto Sans JP',sans-serif;background:#f0f7f2;margin:0;padding:16px;">
<div style="max-width:480px;margin:0 auto;">

  <!-- ヘッダー -->
  <div style="background:#2d7a4f;padding:22px 24px 18px;border-radius:14px;margin-bottom:14px;">
    <div style="color:#ffffff;font-size:22px;font-weight:900;letter-spacing:-0.01em;">今日の服装</div>
    <div style="color:#a8d8b8;font-size:12px;margin-top:5px;">${dateStr} · ${CITY}</div>
  </div>

  <!-- 最低・最高気温 -->
  <table style="width:100%;border-collapse:separate;border-spacing:6px;margin-bottom:14px;">
    <tr>
      <td style="width:50%;text-align:center;padding:12px 6px;background:#ffffff;border-radius:12px;border-top:3px solid #3a7abf;box-shadow:0 2px 8px rgba(45,122,79,0.08);">
        <div style="color:#3a7abf;font-size:10px;letter-spacing:0.08em;margin-bottom:4px;">最低気温</div>
        <div style="font-size:28px;font-weight:700;color:#1a3028;">${minTemp}℃</div>
      </td>
      <td style="width:50%;text-align:center;padding:12px 6px;background:#ffffff;border-radius:12px;border-top:3px solid #c89020;box-shadow:0 2px 8px rgba(45,122,79,0.08);">
        <div style="color:#c89020;font-size:10px;letter-spacing:0.08em;margin-bottom:4px;">最高気温</div>
        <div style="font-size:28px;font-weight:700;color:#1a3028;">${maxTemp}℃</div>
      </td>
    </tr>
  </table>

  <!-- アラート -->
  <div style="background:#fff8f0;border:1.5px solid #e8c898;border-radius:10px;padding:11px 16px;margin-bottom:14px;color:#c06020;font-weight:700;font-size:13px;">
    ▲ ${alert}
  </div>

  <!-- TODAY'S WEATHER -->
  <div style="background:#ffffff;border:1.5px solid #c8dfd0;border-radius:14px;padding:16px;margin-bottom:14px;box-shadow:0 2px 8px rgba(45,122,79,0.06);">
    <div style="font-size:9px;color:#7a9e8a;letter-spacing:0.14em;text-transform:uppercase;margin-bottom:12px;">Today's Weather</div>
    <table style="width:100%;border-collapse:collapse;text-align:center;">
      <tr style="border-bottom:1px solid #e4f0e8;">
        ${timelineData.map(d => `<td style="font-size:9px;color:#7a9e8a;padding-bottom:6px;letter-spacing:0.04em;">${d.h}時</td>`).join('')}
      </tr>
      <tr style="border-bottom:1px solid #e4f0e8;">
        ${timelineData.map(d => `<td style="font-size:11px;font-weight:700;color:#1a3028;padding:6px 0;">${d.label}</td>`).join('')}
      </tr>
      <tr>
        ${timelineData.map(d => `<td style="font-size:9px;color:${d.prec>0?'#3a7abf':'#b0d0bc'};padding-top:6px;">${d.prec>0?d.prec.toFixed(1)+'mm':'-'}</td>`).join('')}
      </tr>
    </table>
    <div style="margin-top:12px;">
      <span style="font-size:12px;font-weight:700;color:#2d7a4f;background:#d0ead9;padding:4px 14px;border-radius:20px;">${umbrella}</span>
    </div>
  </div>

  <!-- 花粉・雨 -->
  <table style="width:100%;border-collapse:separate;border-spacing:6px;margin-bottom:14px;">
    <tr>
      <td style="background:#ffffff;border:1.5px solid #c8dfd0;border-radius:12px;padding:14px 16px;box-shadow:0 2px 8px rgba(45,122,79,0.06);">
        <div style="font-size:9px;color:#7a9e8a;letter-spacing:0.1em;margin-bottom:5px;">花粉</div>
        <div style="font-size:14px;font-weight:700;color:#3a5a48;">${pollenText}</div>
      </td>
      <td style="background:#ffffff;border:1.5px solid #c8dfd0;border-radius:12px;padding:14px 16px;box-shadow:0 2px 8px rgba(45,122,79,0.06);">
        <div style="font-size:9px;color:#7a9e8a;letter-spacing:0.1em;margin-bottom:5px;">雨</div>
        <div style="font-size:14px;font-weight:700;color:#3a5a48;">${rainText}</div>
      </td>
    </tr>
  </table>

  <!-- 西村スタイル -->
  <div style="background:#ffffff;border:1.5px solid #c8dfd0;border-left:4px solid #2d7a4f;border-radius:14px;padding:18px;margin-bottom:20px;box-shadow:0 2px 8px rgba(45,122,79,0.06);">
    <div style="font-size:9px;color:#2d7a4f;letter-spacing:0.14em;text-transform:uppercase;margin-bottom:12px;">● 西村スタイル</div>
    <div style="font-size:14px;line-height:2.0;color:#1a3028;white-space:pre-wrap;">${advice}</div>
  </div>

  ${forecastSection('Tomorrow', weather.tom)}
  ${forecastSection('Day After Tomorrow', weather.da)}

</div>
</body>
</html>`;

    return HtmlService.createHtmlOutput(pageHtml).setTitle('今日の服装 - ' + dateStr);

  } catch(e) {
    const errHtml = `<!DOCTYPE html><html lang="ja"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0"></head>
<body style="font-family:sans-serif;background:#f0f7f2;margin:0;padding:16px;">
<div style="max-width:480px;margin:0 auto;">
  <div style="background:#2d7a4f;padding:20px 24px;border-radius:14px;margin-bottom:14px;">
    <div style="color:#fff;font-size:20px;font-weight:900;">今日の服装</div>
  </div>
  <div style="background:#fff8f0;border:1.5px solid #e8c898;border-radius:12px;padding:16px;color:#c06020;">
    <div style="font-weight:700;font-size:14px;margin-bottom:8px;">▲ データ取得エラー</div>
    <div style="font-size:13px;line-height:1.7;">${e.message}</div>
    <div style="margin-top:12px;font-size:12px;color:#7a9e8a;">しばらく時間をおいてから再度アクセスしてください。</div>
  </div>
</div></body></html>`;
    return HtmlService.createHtmlOutput(errHtml);
  }
}
