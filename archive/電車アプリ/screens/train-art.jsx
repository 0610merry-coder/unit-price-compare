// 6車種の電車イラスト（SVG, CustomPainter相当）
// 横向き・進行方向=右、サイズは viewBox 200x80 基準
// カードの風景枠内に配置される想定

function TrainArt({ type, width = 200 }) {
  const H = (width / 200) * 80;
  const map = {
    hayabusa: HayabusaArt,
    hinotori: HinotoriArt,
    laview: LaviewArt,
    komachi: KomachiArt,
    tobu: TobuArt,
    doctorYellow: DoctorYellowArt,
  };
  const Comp = map[type] || HayabusaArt;
  return (
    <svg viewBox="0 0 200 80" width={width} height={H} style={{ display: 'block' }}>
      <Comp/>
    </svg>
  );
}

// ── ハヤブサ ── 長いノーズの新幹線、白灰ボディ＋濃緑上面＋細赤ピンク帯
function HayabusaArt() {
  return (
    <g>
      <defs>
        <linearGradient id="hb-body" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#F4F2EE"/><stop offset="1" stopColor="#DAD8D2"/>
        </linearGradient>
        <linearGradient id="hb-green" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#0D9A73"/><stop offset="1" stopColor="#0C7C5F"/>
        </linearGradient>
      </defs>
      {/* 車体 */}
      <path d="M10 40 Q10 28 22 26 L140 22 Q180 22 194 42 L194 58 Q194 64 188 64 L14 64 Q10 64 10 60 Z" fill="url(#hb-body)"/>
      {/* 上部グリーン */}
      <path d="M22 26 L140 22 Q180 22 194 42 L194 46 L22 40 Z" fill="url(#hb-green)"/>
      {/* 赤ピンク帯 */}
      <rect x="22" y="43" width="170" height="2.5" fill="#E24C7F"/>
      {/* 前面ガラス */}
      <path d="M168 32 Q184 36 190 46 L174 46 Z" fill="#1C2B35"/>
      {/* 窓 */}
      {[40,60,80,100,120,140].map(x => (
        <rect key={x} x={x} y="36" width="14" height="6" rx="1" fill="#2A4D69"/>
      ))}
      {/* ヘッドライト */}
      <circle cx="189" cy="52" r="2" fill="#FFE14A"/>
      {/* タイヤ */}
      <circle cx="40" cy="66" r="5" fill="#2A2A2A"/>
      <circle cx="160" cy="66" r="5" fill="#2A2A2A"/>
    </g>
  );
}

// ── ひのとり ── 深紅グラデ、黒窓帯、重厚
function HinotoriArt() {
  return (
    <g>
      <defs>
        <linearGradient id="ht-body" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#D93B4A"/><stop offset="0.55" stopColor="#AE1D2B"/><stop offset="1" stopColor="#821521"/>
        </linearGradient>
      </defs>
      <path d="M10 36 Q12 24 28 22 L150 22 Q180 22 192 40 L192 60 Q192 64 186 64 L14 64 Q10 64 10 60 Z" fill="url(#ht-body)"/>
      {/* 黒窓帯 */}
      <path d="M22 32 Q28 30 36 30 L178 30 Q188 34 188 40 L30 40 Q22 40 22 36 Z" fill="#27272C"/>
      {/* 窓 */}
      {[36,56,76,96,116,136,156].map(x => (
        <rect key={x} x={x} y="33" width="14" height="5" rx="0.5" fill="#1B1E23"/>
      ))}
      {/* 下部アクセント */}
      <rect x="14" y="56" width="172" height="3" fill="#D93B4A" opacity="0.7"/>
      {/* 前面ガラス */}
      <path d="M170 30 Q184 34 190 42 L176 42 Z" fill="#1A1F25"/>
      <circle cx="40" cy="66" r="5" fill="#2A2A2A"/>
      <circle cx="160" cy="66" r="5" fill="#2A2A2A"/>
    </g>
  );
}

// ── ラビュー ── 丸く銀色、大きなゴールド窓
function LaviewArt() {
  return (
    <g>
      <defs>
        <linearGradient id="lv-body" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#F2F2F0"/><stop offset="1" stopColor="#DADBD9"/>
        </linearGradient>
      </defs>
      {/* 全体が丸い */}
      <path d="M12 40 Q12 22 34 20 L160 20 Q190 20 192 40 L192 58 Q192 64 186 64 L18 64 Q12 64 12 58 Z" fill="url(#lv-body)"/>
      {/* ゴールド大窓 */}
      {[28,62,96,130,160].map(x => (
        <g key={x}>
          <rect x={x} y="28" width="26" height="18" rx="4" fill="#E8C96A"/>
          <rect x={x+2} y="30" width="22" height="3" rx="1" fill="#FFF0B2"/>
        </g>
      ))}
      {/* 前面ガラス（丸い） */}
      <path d="M170 24 Q188 26 190 40 L172 40 Z" fill="#253038"/>
      {/* スカート */}
      <rect x="14" y="58" width="176" height="5" fill="#50555A"/>
      <circle cx="40" cy="66" r="5" fill="#2A2A2A"/>
      <circle cx="160" cy="66" r="5" fill="#2A2A2A"/>
    </g>
  );
}

// ── こまち ── 白ボディ＋赤屋根＋赤ノーズ＋オリーブ帯
function KomachiArt() {
  return (
    <g>
      <defs>
        <linearGradient id="km-body" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#F8F7F4"/><stop offset="1" stopColor="#E2E2DE"/>
        </linearGradient>
      </defs>
      <path d="M10 40 Q10 28 22 26 L140 22 Q180 22 194 42 L194 58 Q194 64 188 64 L14 64 Q10 64 10 60 Z" fill="url(#km-body)"/>
      {/* 赤屋根 */}
      <path d="M22 26 L140 22 Q180 22 194 42 L194 34 L22 32 Z" fill="#E84D56"/>
      {/* ノーズ先端の赤 */}
      <path d="M186 36 Q194 40 194 48 L180 48 Z" fill="#D93345"/>
      {/* オリーブ帯 */}
      <rect x="14" y="48" width="170" height="3" fill="#88907A"/>
      {/* 窓 */}
      {[36,56,76,96,116,136].map(x => (
        <rect key={x} x={x} y="38" width="14" height="6" rx="1" fill="#26292E"/>
      ))}
      {/* 前面ガラス */}
      <path d="M168 36 Q180 40 186 46 L172 46 Z" fill="#1B232B"/>
      <circle cx="40" cy="66" r="5" fill="#2A2A2A"/>
      <circle cx="160" cy="66" r="5" fill="#2A2A2A"/>
    </g>
  );
}

// ── 東武東上線 ── 箱型、青帯＋オレンジアクセント
function TobuArt() {
  return (
    <g>
      <defs>
        <linearGradient id="tb-body" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#F0F1F3"/><stop offset="1" stopColor="#D5D8DC"/>
        </linearGradient>
      </defs>
      {/* 箱型（角はわずかに丸い） */}
      <rect x="14" y="22" width="176" height="42" rx="6" fill="url(#tb-body)"/>
      {/* 青帯 */}
      <rect x="14" y="44" width="176" height="4" fill="#2B67B8"/>
      {/* ダーク帯 */}
      <rect x="14" y="50" width="176" height="1.5" fill="#808891"/>
      {/* ドア */}
      {[40,90,140].map(x => (
        <rect key={x} x={x} y="28" width="16" height="32" fill="none" stroke="#808891" strokeWidth="0.8"/>
      ))}
      {/* オレンジアクセント（ドア縦・太め） */}
      {[40,90,140].map(x => (
        <rect key={x} x={x-1.5} y="28" width="4" height="32" fill="#E48D2F"/>
      ))}
      {/* 窓 */}
      {[18,62,112,162].map(x => (
        <rect key={x} x={x} y="28" width="20" height="10" rx="1" fill="#22262B"/>
      ))}
      {/* 前面ガラス（フラット） */}
      <rect x="174" y="28" width="14" height="12" rx="1" fill="#1D242C"/>
      <circle cx="40" cy="66" r="5" fill="#2A2A2A"/>
      <circle cx="160" cy="66" r="5" fill="#2A2A2A"/>
    </g>
  );
}

// ── ドクターイエロー ── 明るい黄、青2本ライン
function DoctorYellowArt() {
  return (
    <g>
      <defs>
        <linearGradient id="dy-body" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#F9E44F"/><stop offset="0.6" stopColor="#F1D530"/><stop offset="1" stopColor="#D7BA1C"/>
        </linearGradient>
      </defs>
      <path d="M10 40 Q10 26 24 24 L148 22 Q180 22 194 42 L194 58 Q194 64 188 64 L14 64 Q10 64 10 60 Z" fill="url(#dy-body)"/>
      {/* 青帯2本 */}
      <rect x="14" y="42" width="176" height="2.5" fill="#2B5FAF"/>
      <rect x="14" y="47" width="176" height="1.5" fill="#4879C2"/>
      {/* 窓 */}
      {[36,56,76,96,116,136,156].map(x => (
        <rect key={x} x={x} y="32" width="14" height="6" rx="1" fill="#1F2A35"/>
      ))}
      {/* 前面ガラス */}
      <path d="M170 30 Q184 34 190 42 L176 42 Z" fill="#202831"/>
      <circle cx="40" cy="66" r="5" fill="#2A2A2A"/>
      <circle cx="160" cy="66" r="5" fill="#2A2A2A"/>
    </g>
  );
}

window.TrainArt = TrainArt;
