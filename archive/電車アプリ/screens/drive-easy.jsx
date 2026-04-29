// Drive（かんたん）— Should/Optional 演出を反映
function DriveEasyScreen() {
  const [stars, setStars] = React.useState(3);
  const [popKey, setPopKey] = React.useState(0);
  const [stationArrived, setStationArrived] = React.useState(false);

  // デモ演出: 4秒ごとに★が増える → 5になったら祝福 → 2秒後リセット
  React.useEffect(() => {
    const t = setInterval(() => {
      setStars(s => {
        const n = s >= 5 ? 1 : s + 1;
        setPopKey(k => k + 1);
        if (n === 5) {
          setTimeout(() => setStationArrived(true), 400);
          setTimeout(() => setStationArrived(false), 2800);
        }
        return n;
      });
    }, 2400);
    return () => clearInterval(t);
  }, []);

  return (
    <div style={{
      width: '100%', height: '100%', position: 'relative', overflow: 'hidden',
      fontFamily: '"M PLUS Rounded 1c", system-ui, sans-serif',
      background: 'linear-gradient(180deg, #9BD4F5 0%, #CDEAFB 50%, #FFE9B8 68%, #7FCB6E 68%, #4FA357 100%)',
    }}>
      {/* 太陽 */}
      <div style={{
        position: 'absolute', top: 80, right: 30, width: 74, height: 74,
        borderRadius: 37, background: '#FFD25A', boxShadow: '0 0 34px rgba(255,200,80,0.6)',
      }}/>
      <div style={{ position: 'absolute', top: 130, left: 40, width: 66, height: 26, background: '#fff', borderRadius: 26, boxShadow: '20px -10px 0 -3px #fff' }}/>

      {/* 星（ぽよんアニメ付き） */}
      <div style={{
        position: 'absolute', top: 60, left: 20, display: 'flex', gap: 5,
        background: 'rgba(255,255,255,0.85)', padding: '7px 13px', borderRadius: 22,
        boxShadow: '0 4px 0 rgba(0,0,0,0.08)',
      }}>
        {[1,2,3,4,5].map(i => {
          const on = i <= stars;
          const justPopped = on && i === stars;
          return (
            <span key={`${i}-${justPopped?popKey:0}`} style={{
              fontSize: 22, color: on ? '#FFC83D' : '#E5E5E5', display: 'inline-block',
              filter: on ? 'drop-shadow(0 2px 0 rgba(0,0,0,0.1))' : 'none',
              animation: justPopped ? 'starPop 0.4s ease-out' : 'none',
            }}>★</span>
          );
        })}
      </div>
      {/* 閉じる */}
      <div style={{
        position: 'absolute', top: 60, right: 20, width: 44, height: 44, borderRadius: 22,
        background: '#fff', boxShadow: '0 4px 0 rgba(0,0,0,0.1)',
        display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 22, color: '#2D4A7B',
      }}>×</div>

      {/* 駅チャンス看板（赤フチ点滅） */}
      <div style={{
        position: 'absolute', top: 120, left: '50%', transform: 'translateX(-50%)',
        background: '#fff', padding: '9px 20px', borderRadius: 22,
        boxShadow: '0 6px 0 #E84545',
        fontSize: 20, fontWeight: 900, color: '#E84545',
        display: 'flex', alignItems: 'center', gap: 7, whiteSpace: 'nowrap',
        animation: 'chanceBlink 0.8s ease-in-out infinite',
      }}>
        <span style={{ fontSize: 20 }}>🚩</span>えきが みえたよ！
      </div>

      {/* 電車（選択されたもの = ハヤブサで例示） */}
      <div style={{
        position: 'absolute', top: 220, left: '50%', transform: 'translateX(-50%)',
        filter: 'drop-shadow(0 6px 6px rgba(0,0,0,0.15))',
      }}>
        <window.TrainArt type="hayabusa" width={280}/>
      </div>

      {/* 線路 */}
      <div style={{ position: 'absolute', left: 0, right: 0, top: 340, height: 10, background: '#6B4A2B' }}/>
      {[...Array(10)].map((_,i)=>(
        <div key={i} style={{ position: 'absolute', top: 338, left: i*45, width: 30, height: 8, background: '#8C6A45', borderRadius: 2 }}/>
      ))}

      {/* 3大ボタン */}
      <div style={{
        position: 'absolute', left: 14, right: 14, bottom: 28,
        display: 'flex', gap: 10, justifyContent: 'center',
      }}>
        <BigActionButton label="すすむ" icon="▶" color="#55B84B" shadow="#2E7D32"/>
        <BigActionButton label="ならす" icon="♪" color="#FFB347" shadow="#D1791F"/>
        <BigActionButton label="とまる" icon="■" color="#E84545" shadow="#A8232A"/>
      </div>

      {/* 駅到着カード（Optional） */}
      {stationArrived && (
        <div style={{
          position: 'absolute', inset: 0, background: 'rgba(14,24,36,0.35)',
          display: 'flex', alignItems: 'center', justifyContent: 'center',
          zIndex: 5, animation: 'fadeIn 0.25s ease-out',
        }}>
          <div style={{
            background: '#fff', padding: '22px 28px', borderRadius: 28,
            boxShadow: '0 10px 0 #E84545',
            display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 8,
            animation: 'arrivePop 0.5s cubic-bezier(0.2, 0.9, 0.3, 1.4)',
          }}>
            <div style={{ fontSize: 30 }}>🎉</div>
            <div style={{
              fontSize: 26, fontWeight: 900, color: '#2D4A7B', textAlign: 'center',
            }}>とうきょうに<br/>ついたよ！</div>
          </div>
          {/* 紙吹雪 */}
          {[...Array(14)].map((_,i) => (
            <div key={i} style={{
              position: 'absolute', top: -20,
              left: `${(i * 7.5) % 100}%`,
              width: 10, height: 14,
              background: ['#FFC83D','#E84545','#55B84B','#6EC4FF','#FFB347'][i%5],
              borderRadius: 2,
              animation: `confetti${i%3} ${1.4 + (i%4)*0.2}s ease-in ${(i%5)*0.08}s forwards`,
            }}/>
          ))}
        </div>
      )}

      <style>{`
        @keyframes starPop {
          0%   { transform: scale(1); }
          45%  { transform: scale(1.35); }
          100% { transform: scale(1); }
        }
        @keyframes chanceBlink {
          0%, 100% { box-shadow: 0 6px 0 #E84545, 0 0 0 0 rgba(232,69,69,0); }
          50%      { box-shadow: 0 6px 0 #E84545, 0 0 0 5px rgba(232,69,69,0.45); }
        }
        @keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }
        @keyframes arrivePop {
          0%   { transform: scale(0.6); opacity: 0; }
          70%  { transform: scale(1.08); opacity: 1; }
          100% { transform: scale(1); }
        }
        @keyframes confetti0 {
          0%   { transform: translateY(0) rotate(0); opacity: 1; }
          100% { transform: translateY(700px) rotate(520deg); opacity: 0.9; }
        }
        @keyframes confetti1 {
          0%   { transform: translateY(0) translateX(0) rotate(0); opacity: 1; }
          100% { transform: translateY(700px) translateX(40px) rotate(-420deg); opacity: 0.8; }
        }
        @keyframes confetti2 {
          0%   { transform: translateY(0) translateX(0) rotate(0); opacity: 1; }
          100% { transform: translateY(700px) translateX(-30px) rotate(360deg); opacity: 0.9; }
        }
      `}</style>
    </div>
  );
}

function BigActionButton({ label, icon, color, shadow }) {
  return (
    <div style={{
      flex: 1, height: 108, borderRadius: 26, background: color,
      boxShadow: `0 8px 0 ${shadow}, 0 12px 20px rgba(0,0,0,0.15)`,
      display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center',
      color: '#fff', gap: 2,
    }}>
      <div style={{ fontSize: 34, lineHeight: 1 }}>{icon}</div>
      <div style={{ fontSize: 22, fontWeight: 900 }}>{label}</div>
    </div>
  );
}
window.DriveEasyScreen = DriveEasyScreen;
