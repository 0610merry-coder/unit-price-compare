// Real Drive — 運転席1人称ビュー（走行→踏切→駅 の循環デモ）
function RealDriveScreen() {
  const [notch, setNotch] = React.useState(3);
  const [brake, setBrake] = React.useState(0);
  // scene: 0=走行 / 1=踏切 / 2=駅到着
  const [scene, setScene] = React.useState(0);
  // 踏切の位置（-80 → 480）
  const [crossingY, setCrossingY] = React.useState(-80);
  // 駅のズーム（0=遠く, 1=到着）
  const [stationApproach, setStationApproach] = React.useState(0);

  React.useEffect(() => {
    // シーン循環
    const sceneTimer = setInterval(() => {
      setScene(s => (s + 1) % 3);
    }, 5200);
    return () => clearInterval(sceneTimer);
  }, []);

  React.useEffect(() => {
    if (scene === 0) {
      setNotch(4); setBrake(0); setCrossingY(-80); setStationApproach(0);
    } else if (scene === 1) {
      setNotch(3); setBrake(0); setStationApproach(0);
      // 踏切を手前に流す
      let y = -80;
      const t = setInterval(() => {
        y += 18;
        setCrossingY(y);
        if (y > 500) { clearInterval(t); setCrossingY(-80); }
      }, 60);
      return () => clearInterval(t);
    } else if (scene === 2) {
      setStationApproach(0);
      let a = 0;
      const t = setInterval(() => {
        a += 0.025;
        setStationApproach(Math.min(1, a));
        if (a >= 1) {
          clearInterval(t);
          setNotch(0); setBrake(4);
        } else {
          setNotch(Math.max(1, Math.round(4 - a*4)));
          setBrake(Math.min(4, Math.round(a*4)));
        }
      }, 60);
      return () => clearInterval(t);
    }
  }, [scene]);

  const tieSpeed = notch === 0 ? 0 : 2.6 - notch * 0.38;
  const speedKmh = Math.round((1-stationApproach) * (6 + notch * 12));

  const stationLabel = scene === 2 ? 'とうきょう' : 'つぎは とうきょう';
  const stationSub = scene === 2 ? '● ていしゃちゅう ●' : '●●○○';

  return (
    <div style={{
      width: '100%', height: '100%', position: 'relative', overflow: 'hidden',
      fontFamily: '"M PLUS Rounded 1c", system-ui, sans-serif',
      background: '#0A1018',
      animation: scene !== 2 ? 'trainShake 0.22s infinite' : 'none',
    }}>
      {/* 前方ビュー */}
      <div style={{
        position: 'absolute', left: 0, right: 0, top: 50, height: 460,
        overflow: 'hidden',
      }}>
        {/* 空（時間帯で微妙に変える・ここでは昼） */}
        <div style={{
          position: 'absolute', inset: 0,
          background: 'linear-gradient(180deg, #A8D4F0 0%, #D4E8F5 45%, #F0E8D8 75%, #E8C8A8 100%)',
        }}/>
        {/* 遠くの雲 */}
        <Cloud x={40} y={30} s={0.9}/>
        <Cloud x={220} y={18} s={1.1}/>
        <Cloud x={310} y={48} s={0.7}/>
        {/* 遠くの山並み */}
        <Mountains/>
        {/* 遠景ビル群 */}
        <CityScape/>
        {/* 中景の住宅街（左右） */}
        <Houses side="left"/>
        <Houses side="right"/>
        {/* 電柱と電線（左右複数本） */}
        {[0,1,2,3,4].map(i => {
          const progress = i / 4;
          const s = 0.35 + progress*0.65;
          const y = 90 + progress*200;
          return (
            <React.Fragment key={i}>
              <UtilityPole x={20 - progress*15} y={y} scale={s} side="left"/>
              <UtilityPole x={20 - progress*15} y={y} scale={s} side="right"/>
            </React.Fragment>
          );
        })}
        {/* 電線（斜めに何本か） */}
        <svg style={{ position: 'absolute', inset: 0, width: '100%', height: '100%' }} viewBox="0 0 380 460" preserveAspectRatio="none">
          {[0,1,2].map(i => (
            <g key={i} opacity={0.5 - i*0.1}>
              <line x1="0" y1={100+i*12} x2="190" y2={160+i*18} stroke="#1A1A1A" strokeWidth="0.8"/>
              <line x1="380" y1={100+i*12} x2="190" y2={160+i*18} stroke="#1A1A1A" strokeWidth="0.8"/>
              <line x1="0" y1={220+i*20} x2="190" y2={260+i*14} stroke="#1A1A1A" strokeWidth="1"/>
              <line x1="380" y1={220+i*20} x2="190" y2={260+i*14} stroke="#1A1A1A" strokeWidth="1"/>
            </g>
          ))}
        </svg>
        {/* 架線柱（線路脇の本格的な柱） */}
        {[0,1,2,3,4].map(i => {
          const progress = i / 4;
          const s = 0.3 + progress*0.8;
          const y = 120 + progress*220;
          return (
            <React.Fragment key={'cat'+i}>
              <CatenaryPole x={120 - progress*90} y={y} scale={s} side="left"/>
              <CatenaryPole x={120 - progress*90} y={y} scale={s} side="right"/>
            </React.Fragment>
          );
        })}

        {/* 線路ベース（砂利・バラスト） */}
        <div style={{
          position: 'absolute', left: 0, right: 0, bottom: 0, height: 260,
          background: 'linear-gradient(180deg, rgba(160,150,135,0) 0%, #8A7F6E 30%, #5C5244 80%, #3E352A 100%)',
        }}/>
        {/* 砂利テクスチャ（ドット） */}
        <div style={{
          position: 'absolute', left: 0, right: 0, bottom: 0, height: 220,
          background: `
            radial-gradient(circle at 20% 60%, rgba(0,0,0,0.2) 1px, transparent 2px),
            radial-gradient(circle at 70% 40%, rgba(0,0,0,0.15) 1px, transparent 2px),
            radial-gradient(circle at 45% 80%, rgba(255,255,255,0.1) 1px, transparent 2px)
          `,
          backgroundSize: '20px 20px, 30px 30px, 25px 25px',
          opacity: 0.6,
          pointerEvents: 'none',
        }}/>

        {/* 線路（自線2本） */}
        <Rail offsetX={-30} skew={26}/>
        <Rail offsetX={30} skew={-26}/>
        {/* 隣の線路（左奥） */}
        <Rail offsetX={-130} skew={30} opacity={0.85}/>
        <Rail offsetX={-88}  skew={24} opacity={0.85}/>

        {/* 枕木 */}
        {tieSpeed > 0 && [0,1,2,3,4,5,6,7].map(i => (
          <div key={i} style={{
            position: 'absolute', left: 0, right: 0, bottom: 0,
            animationName: 'tieFlow2',
            animationDuration: `${tieSpeed}s`,
            animationTimingFunction: 'linear',
            animationIterationCount: 'infinite',
            animationDelay: `${-(i * tieSpeed / 8)}s`,
            pointerEvents: 'none',
          }}>
            <Tie2/>
          </div>
        ))}

        {/* 信号機（右奥） */}
        <Signal x={80} y={230}/>

        {/* 先行車両（縦向き・奥に消えていく） */}
        {scene === 0 && (
          <div style={{
            position: 'absolute', bottom: 180, left: '50%',
            transform: 'translateX(calc(-50% + 4px))',
            filter: 'drop-shadow(0 4px 8px rgba(0,0,0,0.5)) contrast(1.05)',
          }}>
            <TrainFrontView/>
          </div>
        )}

        {/* 踏切（シーン1で画面に流れてくる） */}
        {scene === 1 && crossingY > -60 && (
          <div style={{
            position: 'absolute', left: 0, right: 0, top: crossingY,
            pointerEvents: 'none',
          }}>
            <RailwayCrossing/>
          </div>
        )}

        {/* 駅ホーム（シーン2で拡大表示） */}
        {scene === 2 && (
          <div style={{
            position: 'absolute', left: 0, right: 0, bottom: 0, top: 0,
            pointerEvents: 'none',
          }}>
            <Station approach={stationApproach}/>
          </div>
        )}
      </div>

      {/* 運転室フレーム（暗い縁） */}
      <div style={{
        position: 'absolute', top: 50, left: 0, right: 0, bottom: 356,
        pointerEvents: 'none', zIndex: 2,
        boxShadow: 'inset 0 14px 20px rgba(0,0,0,0.55), inset 18px 0 28px rgba(0,0,0,0.5), inset -18px 0 28px rgba(0,0,0,0.5)',
      }}/>

      {/* 電光掲示板（右上） */}
      <div style={{
        position: 'absolute', top: 62, right: 12, zIndex: 3,
        background: '#0A0602', borderRadius: 10,
        border: '2px solid #3A2610',
        padding: '5px 11px',
        boxShadow: 'inset 0 0 14px rgba(255,140,40,0.2), 0 3px 0 rgba(0,0,0,0.5)',
      }}>
        <div style={{
          fontSize: 10, fontWeight: 900, color: '#FFB84A',
          textShadow: '0 0 6px #FF8A1A', letterSpacing: 1,
        }}>{scene === 2 ? 'ただいま' : 'つぎは'}</div>
        <div style={{
          fontSize: 20, fontWeight: 900, color: '#FFB84A',
          textShadow: '0 0 10px #FF8A1A', fontFamily: '"DotGothic16", monospace',
          letterSpacing: 2, lineHeight: 1,
        }}>{stationLabel.replace('つぎは ','')}</div>
        <div style={{ fontSize: 9, color: '#FFB84A', opacity: 0.85, textAlign: 'center', letterSpacing: 2 }}>{stationSub}</div>
      </div>

      {/* 左上ミニメーター */}
      <div style={{
        position: 'absolute', top: 62, left: 12,
        display: 'flex', flexDirection: 'column', gap: 5, zIndex: 3,
      }}>
        <MiniDial label="スピード" value={String(speedKmh).padStart(2,'0')} unit="km/h" color="#FFB84A"/>
        <MiniDial label="つぎえき" value={scene === 2 ? '0.0' : (1.2 - stationApproach*1.2).toFixed(1)} unit="km" color="#6EC4FF"/>
      </div>

      {/* 運転台コンソール */}
      <div style={{
        position: 'absolute', left: 0, right: 0, bottom: 0, height: 356,
        background: 'linear-gradient(180deg, #1A2030 0%, #0A0E16 100%)',
        borderTop: '3px solid #0A0E16',
        boxShadow: 'inset 0 4px 0 rgba(255,255,255,0.04)',
        padding: '14px 14px 20px',
        display: 'flex', flexDirection: 'column', gap: 10,
        zIndex: 4,
      }}>
        <div style={{ display: 'flex', gap: 10, alignItems: 'center' }}>
          <NotchDisplay label="マスコン" level={notch} max={5} color="#55B84B" prefix="P"/>
          <NotchDisplay label="ブレーキ" level={brake} max={5} color="#6EC4FF" prefix="B"/>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 8 }}>
          <JogButton label="アクセル" op="+" color="#55B84B" shadow="#2E7D32"/>
          <JogButton label="ブレーキ" op="+" color="#6EC4FF" shadow="#2B6A9E"/>
          <JogButton label="アクセル" op="−" color="#55B84B" shadow="#2E7D32"/>
          <JogButton label="ブレーキ" op="−" color="#6EC4FF" shadow="#2B6A9E"/>
        </div>

        <div style={{
          height: 54, borderRadius: 27, background: '#E84545',
          boxShadow: '0 6px 0 #8A1F24, inset 0 0 0 4px rgba(255,255,255,0.22)',
          display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 10,
          color: '#fff', fontSize: 20, fontWeight: 900,
        }}>
          <div style={{
            width: 26, height: 26, borderRadius: 13, background: '#fff', color: '#E84545',
            display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 16, fontWeight: 900,
          }}>!</div>
          ひじょう ていし
        </div>
      </div>

      <style>{`
        @keyframes trainShake {
          0%   { transform: translate(0, 0); }
          25%  { transform: translate(0, -0.6px); }
          50%  { transform: translate(0.4px, 0.4px); }
          75%  { transform: translate(-0.3px, 0); }
          100% { transform: translate(0, 0); }
        }
        @keyframes tieFlow2 {
          0%   { transform: translateY(-240px) scale(0.15); opacity: 0; }
          12%  { opacity: 0.9; }
          100% { transform: translateY(10px) scale(1.5); opacity: 1; }
        }
        @keyframes crossingBlink {
          0%,49%   { opacity: 1; }
          50%,100% { opacity: 0.2; }
        }
        @keyframes signalGlow {
          0%,100% { filter: drop-shadow(0 0 4px rgba(255,60,60,0.9)); }
          50%     { filter: drop-shadow(0 0 8px rgba(255,60,60,1)); }
        }
      `}</style>
    </div>
  );
}

// 先行車両を縦向き（奥に向かう）で描く
function TrainFrontView() {
  return (
    <svg width="56" height="70" viewBox="0 0 56 70">
      {/* 影 */}
      <ellipse cx="28" cy="66" rx="24" ry="3" fill="rgba(0,0,0,0.3)"/>
      {/* 車体（台形: 下が広く・上が狭い） */}
      <path d="M 10 62 L 46 62 L 42 14 Q 28 8 14 14 Z" fill="#F5F5F5" stroke="#555" strokeWidth="0.5"/>
      {/* 屋根 */}
      <path d="M 14 14 Q 28 8 42 14 L 40 18 Q 28 12 16 18 Z" fill="#8A8A8A"/>
      {/* フロントガラス */}
      <path d="M 17 20 Q 28 14 39 20 L 37 34 L 19 34 Z" fill="#2B3A50" opacity="0.85"/>
      <path d="M 19 22 Q 28 17 37 22 L 36 26 L 20 26 Z" fill="#5A7A95" opacity="0.4"/>
      {/* 額帯 */}
      <rect x="15" y="34" width="26" height="5" fill="#D63838"/>
      {/* ヘッドライト */}
      <circle cx="18" cy="42" r="2.4" fill="#FFF8D8" stroke="#D0C088" strokeWidth="0.3"/>
      <circle cx="38" cy="42" r="2.4" fill="#FFF8D8" stroke="#D0C088" strokeWidth="0.3"/>
      {/* 下部スカート */}
      <rect x="11" y="50" width="34" height="12" fill="#DDD"/>
      <rect x="11" y="58" width="34" height="4" fill="#888"/>
      {/* サイドライン */}
      <line x1="12" y1="38" x2="14" y2="60" stroke="#C8C8C8" strokeWidth="0.5"/>
      <line x1="44" y1="38" x2="42" y2="60" stroke="#C8C8C8" strokeWidth="0.5"/>
      {/* 連結器 */}
      <rect x="24" y="62" width="8" height="4" fill="#444"/>
    </svg>
  );
}

function Cloud({ x, y, s }) {
  return (
    <svg style={{ position: 'absolute', left: x, top: y, pointerEvents: 'none' }}
         width={60*s} height={22*s} viewBox="0 0 60 22">
      <ellipse cx="15" cy="14" rx="12" ry="7" fill="#fff" opacity="0.95"/>
      <ellipse cx="30" cy="11" rx="14" ry="8" fill="#fff" opacity="0.95"/>
      <ellipse cx="45" cy="14" rx="11" ry="6" fill="#fff" opacity="0.95"/>
    </svg>
  );
}

function Mountains() {
  return (
    <svg style={{ position: 'absolute', left: 0, right: 0, top: 80, width: '100%', height: 50 }}
         viewBox="0 0 380 50" preserveAspectRatio="none">
      <path d="M 0 50 L 40 30 L 80 38 L 130 18 L 180 32 L 230 22 L 290 36 L 340 24 L 380 32 L 380 50 Z"
            fill="#8BA8B8" opacity="0.6"/>
      <path d="M 0 50 L 60 38 L 120 44 L 180 35 L 240 42 L 320 32 L 380 40 L 380 50 Z"
            fill="#6B8A9A" opacity="0.5"/>
    </svg>
  );
}

function CityScape() {
  return (
    <svg style={{ position: 'absolute', left: 0, right: 0, top: 115, width: '100%', height: 40 }}
         viewBox="0 0 380 40" preserveAspectRatio="none">
      {[0, 20, 50, 85, 120, 160, 200, 240, 280, 320, 350].map((x, i) => {
        const h = 15 + (i%4)*5;
        return <rect key={i} x={x} y={40-h} width={15 + (i%3)*4} height={h} fill="#7A8898" opacity={0.5 + (i%3)*0.1}/>
      })}
    </svg>
  );
}

function Houses({ side }) {
  const list = [
    { w: 48, h: 52, color: '#C89A7A', roof: '#6B4A3A' },
    { w: 42, h: 44, color: '#B89577', roof: '#8B3E2F' },
    { w: 52, h: 58, color: '#D4A788', roof: '#5A4030' },
    { w: 38, h: 40, color: '#A68665', roof: '#6B4A3A' },
  ];
  return (
    <div style={{
      position: 'absolute', top: 140, [side]: 4, bottom: 255, width: 95,
      display: 'flex', alignItems: 'flex-end', gap: 2,
      flexDirection: side === 'right' ? 'row-reverse' : 'row',
    }}>
      {list.map((h, i) => (
        <div key={i} style={{
          width: h.w * 0.55, height: h.h * 0.8, background: h.color,
          position: 'relative', boxShadow: 'inset -6px 0 8px rgba(0,0,0,0.2)',
        }}>
          <div style={{
            position: 'absolute', top: -8, left: -3, right: -3, height: 12,
            background: h.roof, clipPath: 'polygon(0 100%, 50% 0, 100% 100%)',
          }}/>
          <div style={{ position: 'absolute', top: '25%', left: '20%', width: 5, height: 6, background: '#FFE88A' }}/>
          <div style={{ position: 'absolute', top: '25%', right: '20%', width: 5, height: 6, background: '#3A4555' }}/>
          <div style={{ position: 'absolute', top: '55%', left: '35%', width: 6, height: 10, background: '#3A4555' }}/>
        </div>
      ))}
    </div>
  );
}

function UtilityPole({ x, y, scale, side }) {
  const h = 70 * scale;
  return (
    <div style={{
      position: 'absolute', top: y, [side]: x,
      width: 2*scale, height: h, background: '#2A2218', opacity: 0.85,
    }}>
      {/* 変圧器 */}
      <div style={{
        position: 'absolute', top: 8*scale, left: side==='left' ? '100%' : undefined, right: side==='right' ? '100%' : undefined,
        width: 6*scale, height: 8*scale, background: '#3A2E20',
      }}/>
      {/* 碍子腕 */}
      <div style={{ position: 'absolute', top: 16*scale, left: -8*scale, width: 20*scale, height: 1.5*scale, background: '#2A2218' }}/>
      <div style={{ position: 'absolute', top: 24*scale, left: -8*scale, width: 20*scale, height: 1.5*scale, background: '#2A2218' }}/>
    </div>
  );
}

function CatenaryPole({ x, y, scale, side }) {
  const h = 90 * scale;
  return (
    <div style={{
      position: 'absolute', top: y, [side]: x,
      width: 2.5*scale, height: h, background: '#3A3A3A', opacity: 0.9 - (1-scale)*0.2,
    }}>
      <div style={{
        position: 'absolute', top: 4, left: side==='left' ? 0 : undefined, right: side==='right' ? 0 : undefined,
        width: 36*scale, height: 1.8*scale, background: '#3A3A3A',
      }}/>
      <div style={{
        position: 'absolute', top: 14*scale, left: side==='left' ? 0 : undefined, right: side==='right' ? 0 : undefined,
        width: 30*scale, height: 1.5*scale, background: '#3A3A3A',
      }}/>
    </div>
  );
}

function Signal({ x, y }) {
  return (
    <div style={{ position: 'absolute', left: x, top: y, animation: 'signalGlow 1.4s infinite', zIndex: 1 }}>
      <div style={{ width: 3, height: 30, background: '#3A3A3A' }}/>
      <div style={{
        position: 'absolute', top: -2, left: -6, width: 16, height: 22,
        background: '#1A1A1A', borderRadius: 3, display: 'flex',
        flexDirection: 'column', alignItems: 'center', justifyContent: 'space-evenly',
        padding: 2,
      }}>
        <div style={{ width: 5, height: 5, borderRadius: 3, background: '#FF3030', boxShadow: '0 0 6px #FF3030' }}/>
        <div style={{ width: 5, height: 5, borderRadius: 3, background: '#2A2A2A' }}/>
      </div>
    </div>
  );
}

function Rail({ offsetX, skew, opacity = 1 }) {
  return (
    <div style={{
      position: 'absolute', bottom: 0, left: '50%',
      width: 5, height: 260, background: 'linear-gradient(180deg, rgba(200,200,200,0.4) 0%, #D8D8D8 100%)', opacity,
      transformOrigin: 'bottom center', transform: `translateX(${offsetX}px) skewX(${skew}deg)`,
      boxShadow: '0 0 4px rgba(255,255,255,0.4)',
    }}/>
  );
}

function Tie2() {
  return (
    <div style={{
      position: 'absolute', left: '50%', bottom: 0,
      width: 150, height: 8, background: 'linear-gradient(180deg, #4E3A26 0%, #2E2218 100%)',
      transform: 'translateX(-50%)', borderRadius: 1,
      boxShadow: '0 1px 2px rgba(0,0,0,0.4)',
    }}/>
  );
}

// 踏切（画面下に流れてくる）
function RailwayCrossing() {
  return (
    <div style={{ position: 'relative', width: '100%', height: 80 }}>
      {/* 警報機（左右） */}
      {['left','right'].map(side => (
        <div key={side} style={{
          position: 'absolute', [side]: 15, top: -40,
        }}>
          {/* 柱 */}
          <div style={{ width: 3, height: 70, background: '#F5C842', margin: '0 auto' }}/>
          {/* 警報灯（X型の赤丸2つ） */}
          <div style={{ position: 'absolute', top: -12, left: -20, width: 46, height: 28 }}>
            <div style={{
              position: 'absolute', top: 0, left: 4, width: 14, height: 14, borderRadius: 7,
              background: '#E82020', animation: 'crossingBlink 0.8s infinite',
              boxShadow: '0 0 10px #E82020',
            }}/>
            <div style={{
              position: 'absolute', top: 0, right: 4, width: 14, height: 14, borderRadius: 7,
              background: '#E82020', animation: 'crossingBlink 0.8s infinite 0.4s',
              boxShadow: '0 0 10px #E82020',
            }}/>
            {/* 上の✕マーク */}
            <svg style={{ position: 'absolute', top: -16, left: 8 }} width="30" height="16" viewBox="0 0 30 16">
              <path d="M 2 2 L 28 14 M 2 14 L 28 2" stroke="#F5C842" strokeWidth="3"/>
              <path d="M 2 2 L 28 14 M 2 14 L 28 2" stroke="#000" strokeWidth="1"/>
            </svg>
          </div>
          {/* 遮断棒 */}
          <div style={{
            position: 'absolute', top: 20,
            [side === 'left' ? 'left' : 'right']: 3,
            width: 140, height: 5,
            background: 'repeating-linear-gradient(90deg, #E82020 0 12px, #F5F5F5 12px 24px)',
            transformOrigin: side === 'left' ? 'left center' : 'right center',
            transform: 'rotate(0deg)',
            border: '0.5px solid #000',
          }}/>
        </div>
      ))}
      {/* 道路（横断面） */}
      <div style={{
        position: 'absolute', top: 46, left: 0, right: 0, height: 30,
        background: 'linear-gradient(180deg, #3A3A3A 0%, #2A2A2A 100%)',
      }}>
        <div style={{
          position: 'absolute', top: '50%', left: 10, right: 10, height: 2,
          background: 'repeating-linear-gradient(90deg, #F5D842 0 12px, transparent 12px 22px)',
        }}/>
      </div>
    </div>
  );
}

// 駅（ホーム・屋根・駅名標）
function Station({ approach }) {
  const scale = 0.5 + approach * 1.5;
  const opacity = approach;
  return (
    <div style={{
      position: 'absolute', inset: 0,
      opacity,
      transform: `scale(${scale})`, transformOrigin: 'center bottom',
      transition: 'none',
    }}>
      {/* ホーム屋根 */}
      <div style={{
        position: 'absolute', bottom: 140, left: -20, right: -20, height: 50,
        background: 'linear-gradient(180deg, #E8E0D0 0%, #C8BEA8 100%)',
        borderBottom: '3px solid #6B5A42',
        boxShadow: '0 6px 12px rgba(0,0,0,0.3)',
      }}>
        {/* 支柱 */}
        {[30, 130, 230, 330].map(x => (
          <div key={x} style={{
            position: 'absolute', left: x, top: 50, width: 6, height: 80,
            background: '#8A7A5A',
          }}/>
        ))}
      </div>
      {/* 駅名標（緑） */}
      <div style={{
        position: 'absolute', left: '50%', bottom: 200, transform: 'translateX(-50%)',
        width: 140, background: '#1E7E4C', border: '3px solid #fff',
        padding: '8px 6px', textAlign: 'center',
        boxShadow: '0 4px 0 #0E4A2C, 0 6px 10px rgba(0,0,0,0.4)',
        borderRadius: 4,
      }}>
        <div style={{ fontSize: 10, color: '#FFE', opacity: 0.9 }}>◀ しんじゅく</div>
        <div style={{ fontSize: 22, color: '#fff', fontWeight: 900, letterSpacing: 2, lineHeight: 1.1 }}>とうきょう</div>
        <div style={{ fontSize: 9, color: '#FFE', opacity: 0.9, fontFamily: 'serif' }}>TOKYO</div>
        <div style={{ fontSize: 10, color: '#FFE', opacity: 0.9 }}>ゆうらくちょう ▶</div>
      </div>
      {/* ホーム床（黄色いライン＋タイル） */}
      <div style={{
        position: 'absolute', bottom: 0, left: 0, right: 0, height: 140,
        background: 'linear-gradient(180deg, #B8B0A0 0%, #8A8070 60%, #5E554A 100%)',
      }}>
        {/* 点字ブロック */}
        <div style={{
          position: 'absolute', top: 30, left: 0, right: 0, height: 14,
          background: `repeating-linear-gradient(90deg, #F5C842 0 10px, #E0B030 10px 14px)`,
        }}/>
        {/* ベンチ */}
        <div style={{ position: 'absolute', bottom: 50, left: 60, width: 50, height: 18, background: '#6B4A3A', borderRadius: 2 }}>
          <div style={{ position: 'absolute', bottom: -14, left: 4, width: 4, height: 14, background: '#4A3020' }}/>
          <div style={{ position: 'absolute', bottom: -14, right: 4, width: 4, height: 14, background: '#4A3020' }}/>
        </div>
        <div style={{ position: 'absolute', bottom: 50, right: 60, width: 50, height: 18, background: '#6B4A3A', borderRadius: 2 }}>
          <div style={{ position: 'absolute', bottom: -14, left: 4, width: 4, height: 14, background: '#4A3020' }}/>
          <div style={{ position: 'absolute', bottom: -14, right: 4, width: 4, height: 14, background: '#4A3020' }}/>
        </div>
      </div>
    </div>
  );
}

function MiniDial({ label, value, unit, color }) {
  return (
    <div style={{
      width: 88, padding: '5px 8px', borderRadius: 10,
      background: 'rgba(10,14,22,0.72)', border: '1.5px solid #2A3A58',
      display: 'flex', flexDirection: 'column', alignItems: 'center',
      backdropFilter: 'blur(4px)',
    }}>
      <div style={{ fontSize: 9, color: '#9AB0CC', fontWeight: 700 }}>{label}</div>
      <div style={{
        fontSize: 24, fontWeight: 900, color,
        textShadow: `0 0 8px ${color}88`,
        fontFamily: '"DotGothic16", monospace', lineHeight: 1,
      }}>{value}</div>
      <div style={{ fontSize: 8, color: '#9AB0CC' }}>{unit}</div>
    </div>
  );
}

function NotchDisplay({ label, level, max, color, prefix }) {
  return (
    <div style={{
      flex: 1, background: 'rgba(0,0,0,0.5)', borderRadius: 10,
      border: '1.5px solid #2A3A58', padding: '6px 10px',
    }}>
      <div style={{
        fontSize: 10, color: '#9AB0CC', fontWeight: 700, marginBottom: 4,
        display: 'flex', justifyContent: 'space-between',
      }}>
        <span>{label}</span>
        <span style={{ color, fontFamily: '"DotGothic16", monospace', fontSize: 13 }}>
          {prefix}{level}
        </span>
      </div>
      <div style={{ display: 'flex', gap: 3 }}>
        {[...Array(max)].map((_,i)=>(
          <div key={i} style={{
            flex: 1, height: 12, borderRadius: 2,
            background: i < level ? color : 'rgba(255,255,255,0.08)',
            boxShadow: i < level ? `0 0 6px ${color}88` : 'none',
            transition: 'background 0.3s',
          }}/>
        ))}
      </div>
    </div>
  );
}

function JogButton({ label, op, color, shadow }) {
  return (
    <div style={{
      height: 58, borderRadius: 16, background: color,
      boxShadow: `0 5px 0 ${shadow}`,
      display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 8,
      color: '#fff', fontWeight: 900,
    }}>
      <div style={{ fontSize: 15 }}>{label}</div>
      <div style={{
        width: 28, height: 28, borderRadius: 14, background: 'rgba(255,255,255,0.25)',
        display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 18,
      }}>{op}</div>
    </div>
  );
}

window.RealDriveScreen = RealDriveScreen;
