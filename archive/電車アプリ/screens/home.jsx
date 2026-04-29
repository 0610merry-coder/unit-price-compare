// Home — 時間帯で空が変わる（朝/昼/夕/夜）
const TIME_THEMES = {
  morning: {
    label: '朝', sky: 'linear-gradient(180deg, #FFD8B0 0%, #FFE9B8 55%, #FFF4DC 100%)',
    sunColor: '#FFD25A', sunGlow: 'rgba(255,200,80,0.55)',
    titleColor: '#B24A3A',
  },
  noon: {
    label: '昼', sky: 'linear-gradient(180deg, #CDEAFB 0%, #FFE9B8 55%, #FFF4DC 100%)',
    sunColor: '#FFD25A', sunGlow: 'rgba(255,200,80,0.55)',
    titleColor: '#2D4A7B',
  },
  evening: {
    label: '夕', sky: 'linear-gradient(180deg, #6B3A70 0%, #E86B4A 55%, #FFB876 100%)',
    sunColor: '#FF7A4A', sunGlow: 'rgba(255,130,70,0.7)',
    titleColor: '#FFF4DC',
  },
  night: {
    label: '夜', sky: 'linear-gradient(180deg, #0E1838 0%, #1C2A5A 55%, #3A4B80 100%)',
    sunColor: '#FFF4DC', sunGlow: 'rgba(255,244,220,0.5)',
    titleColor: '#FFF4DC',
  },
};

function HomeScreen({ theme = 'noon' }) {
  const th = TIME_THEMES[theme] || TIME_THEMES.noon;
  const isDark = theme === 'night' || theme === 'evening';
  return (
    <div style={{
      width: '100%', height: '100%', position: 'relative', overflow: 'hidden',
      fontFamily: '"M PLUS Rounded 1c", system-ui, sans-serif',
      background: th.sky, transition: 'background 0.6s',
    }}>
      {/* 太陽/月 */}
      <div style={{
        position: 'absolute', top: 80, right: -40, width: 170, height: 170,
        borderRadius: '50%',
        background: `radial-gradient(circle, ${th.sunColor} 0%, ${th.sunColor} 70%)`,
        boxShadow: `0 0 70px ${th.sunGlow}`,
        opacity: theme === 'night' ? 0.9 : 1,
      }}/>
      {/* 星（夜） */}
      {theme === 'night' && [...Array(10)].map((_,i)=>(
        <div key={i} style={{
          position: 'absolute', top: 70 + (i*23)%120, left: 30 + (i*51)%260,
          width: 3, height: 3, borderRadius: 2, background: '#fff',
          boxShadow: '0 0 4px #fff', opacity: 0.85,
        }}/>
      ))}
      {/* 雲 */}
      {theme !== 'night' && (
        <>
          <div style={{ position: 'absolute', top: 140, left: 30, width: 80, height: 32, background: '#fff', borderRadius: 32, boxShadow: '26px -12px 0 -4px #fff, -22px -8px 0 -6px #fff', opacity: theme==='evening'?0.6:1 }}/>
          <div style={{ position: 'absolute', top: 230, left: 220, width: 60, height: 22, background: '#fff', borderRadius: 22, boxShadow: '18px -8px 0 -3px #fff', opacity: theme==='evening'?0.6:1 }}/>
        </>
      )}

      {/* 芝生 */}
      <div style={{
        position: 'absolute', left: 0, right: 0, bottom: 0, height: 260,
        background: isDark
          ? 'linear-gradient(180deg, #2E5C3E 0%, #1A3A26 100%)'
          : 'linear-gradient(180deg, #7FCB6E 0%, #4FA357 100%)',
        borderTopLeftRadius: '50% 40px', borderTopRightRadius: '50% 40px',
        transition: 'background 0.6s',
      }}/>
      {/* 線路 */}
      <div style={{ position: 'absolute', left: 0, right: 0, bottom: 140, height: 22, background: '#6B4A2B' }}/>
      {[...Array(8)].map((_,i)=>(
        <div key={i} style={{
          position: 'absolute', bottom: 124, left: i*55, width: 36, height: 8,
          background: '#8C6A45', borderRadius: 2,
        }}/>
      ))}

      {/* 電車（ドクターイエロー） */}
      <div style={{
        position: 'absolute', bottom: 168, left: '50%', transform: 'translateX(-50%)',
        filter: 'drop-shadow(0 6px 6px rgba(0,0,0,0.15))',
      }}>
        <window.TrainArt type="doctorYellow" width={260}/>
      </div>

      {/* タイトル */}
      <div style={{
        position: 'absolute', top: 95, left: 0, right: 0, textAlign: 'center',
        fontSize: 46, fontWeight: 900, color: th.titleColor,
        textShadow: isDark
          ? '0 3px 0 rgba(0,0,0,0.3)'
          : '0 4px 0 #fff, 0 6px 0 rgba(0,0,0,0.08)',
        letterSpacing: 2, lineHeight: 1.1, transition: 'color 0.6s',
      }}>
        でんしゃ<br/>あそび
      </div>

      {/* はじめる */}
      <div style={{
        position: 'absolute', bottom: 40, left: '50%', transform: 'translateX(-50%)',
        width: 300, height: 96, borderRadius: 48,
        background: 'linear-gradient(180deg, #FF6B6B 0%, #E84545 100%)',
        boxShadow: '0 8px 0 #B32A2A, 0 14px 24px rgba(0,0,0,0.2)',
        display: 'flex', alignItems: 'center', justifyContent: 'center',
        gap: 14, color: '#fff', fontSize: 40, fontWeight: 900,
      }}>
        <span style={{ fontSize: 44 }}>▶</span>はじめる
      </div>

      {/* 設定 */}
      <div style={{
        position: 'absolute', top: 60, left: 20, width: 44, height: 44, borderRadius: 22,
        background: 'rgba(255,255,255,0.8)', display: 'flex', alignItems: 'center',
        justifyContent: 'center', fontSize: 22, color: '#2D4A7B',
      }}>⚙</div>

      {/* 時間帯バッジ（デモ用・右上） */}
      <div style={{
        position: 'absolute', top: 60, right: 20, padding: '6px 14px',
        background: 'rgba(255,255,255,0.85)', borderRadius: 18,
        fontSize: 13, fontWeight: 800, color: '#2D4A7B',
        boxShadow: '0 3px 0 rgba(0,0,0,0.08)',
      }}>
        {th.label}
      </div>
    </div>
  );
}

window.HomeScreen = HomeScreen;
window.TIME_THEMES = TIME_THEMES;
